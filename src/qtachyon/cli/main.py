import os
import json
import typer
import numpy as np
import scipy.sparse as sp
from typing import Optional, List
from rich.console import Console

from qtachyon import __version__
from qtachyon.problems._registry import REGISTRY, generate_catalogue_markdown
from qtachyon.encode.builder import build_from_spec, write_build_directory
from qtachyon.core.instance import QUBOInstance
from qtachyon.inspect.stats import nnz, density, dynamic_range_db
from qtachyon.inspect.embedding import analyze_embedding_feasibility
from qtachyon.inspect.adversarial import audit_qubo
from qtachyon.baseline.reference import compute_reference_energies, evaluate_energy_decomposition
from qtachyon.report.schema import InspectionReport, EmbeddingStats, ReferenceBaseline
from qtachyon.report.markdown import generate_markdown_report
from qtachyon.export import export_dimod, export_qplib, export_lp, export_graphml
from qtachyon.viz import plot_heatmap, plot_sparsity, plot_constraint_graph

app = typer.Typer(help="qtachyon — Aerospace QUBO formulation toolkit.")
console = Console()
err_console = Console(stderr=True)

@app.command()
def catalogue(output: str = "docs/aerospace-problem-catalogue.md"):
    """Regenerate docs/aerospace-problem-catalogue.md from registered problem domains."""
    try:
        generate_catalogue_markdown(output)
        console.print(f"[green]Successfully generated aerospace problem catalogue in: {output}[/green]")
    except Exception as e:
        err_console.print(f"[red]Error generating catalogue: {e}[/red]")
        raise typer.Exit(code=1)

@app.command(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def build(
    domain: str,
    planted_seed: int = 42,
    out_dir: str = "qubo_build",
    ctx: typer.Context = None
):
    """Compile a registered problem domain into a QUBO build directory."""
    if domain not in REGISTRY:
        err_console.print(f"[red]Error: problem domain '{domain}' is not registered.[/red]")
        err_console.print("Registered domains: " + ", ".join(REGISTRY.keys()))
        raise typer.Exit(code=1)
        
    # Parse extra kwargs from ctx
    extra_kwargs = {}
    if ctx and ctx.args:
        i = 0
        while i < len(ctx.args):
            arg = ctx.args[i]
            if arg.startswith("--"):
                key = arg[2:]
                # Check if next element exists and is not an option
                if i + 1 < len(ctx.args) and not ctx.args[i+1].startswith("--"):
                    val = ctx.args[i+1]
                    try:
                        val = int(val)
                    except ValueError:
                        try:
                            val = float(val)
                        except ValueError:
                            pass
                    extra_kwargs[key] = val
                    i += 2
                else:
                    extra_kwargs[key] = True
                    i += 1
            else:
                i += 1
                
    try:
        cls = REGISTRY[domain]
        problem_instance = cls(**extra_kwargs)
        spec = problem_instance.to_spec()
        
        # Ensure we use the planted seed instance parameters
        planted_data = problem_instance.planted_instance(planted_seed)
        spec.baseline_reference = planted_data.get("reference", {})
        
        instance = build_from_spec(spec)
        write_build_directory(out_dir, spec, instance)
        
        console.print(f"[green]Successfully compiled '{domain}' QUBO into: {out_dir}[/green]")
    except Exception as e:
        err_console.print(f"[red]Error building QUBO: {e}[/red]")
        raise typer.Exit(code=1)

@app.command()
def inspect(qubo_build_dir: str):
    """Audit a built QUBO and produce an adversarial inspection report."""
    if not os.path.exists(qubo_build_dir):
        err_console.print(f"[red]Error: build directory '{qubo_build_dir}' does not exist.[/red]")
        raise typer.Exit(code=1)
        
    try:
        # Load varmap, constraints, and penalty regime
        varmap_path = os.path.join(qubo_build_dir, "varmap.json")
        constraints_path = os.path.join(qubo_build_dir, "constraints.json")
        penalty_path = os.path.join(qubo_build_dir, "penalty_regime.json")
        q_path = os.path.join(qubo_build_dir, "Q.npz")
        
        with open(varmap_path, "r") as f:
            varmap = json.load(f)
        with open(constraints_path, "r") as f:
            constraints_info = json.load(f)
        with open(penalty_path, "r") as f:
            penalty_info = json.load(f)
            
        Q_sparse = sp.load_npz(q_path)
        Q_dense = Q_sparse.toarray()
        
        # Load linear and quadratic terms from Q
        binary_variables = penalty_info.get("binary_variables", [])
        var_to_idx = {var: i for i, var in enumerate(binary_variables)}
        
        linear = {}
        quadratic = {}
        
        # Populate linear
        for i, var in enumerate(binary_variables):
            linear[var] = float(Q_dense[i, i])
            
        # Populate quadratic
        for i, u in enumerate(binary_variables):
            for j in range(i + 1, len(binary_variables)):
                v = binary_variables[j]
                val = float(Q_dense[i, j])
                if abs(val) > 1e-9:
                    quadratic[(u, v)] = val
                    
        instance = QUBOInstance(
            linear=linear,
            quadratic=quadratic,
            offset=penalty_info.get("offset", 0.0),
            variable_map=varmap,
            constraints_info=constraints_info
        )
        
        # 1. Compute stats
        n_vars = len(binary_variables)
        dens = density(Q_dense)
        dr = dynamic_range_db(Q_dense)
        
        # 2. Run embedding dry-run
        emb_results = analyze_embedding_feasibility(quadratic, binary_variables)
        emb_stats = {}
        for topo, data in emb_results.items():
            if data.get("success", False):
                emb_stats[topo] = EmbeddingStats(
                    success=True,
                    max_chain_length=data.get("max_chain_length", 0),
                    avg_chain_length=data.get("avg_chain_length", 0.0),
                    qubits_used=data.get("qubits_used", 0)
                )
            else:
                emb_stats[topo] = EmbeddingStats(
                    success=False,
                    error=data.get("error", "Failed")
                )
                
        # 3. Solve with classical baseline
        bqm = instance.to_bqm()
        solver_results = compute_reference_energies(bqm, num_reads=100)
        best_sol = solver_results["best_overall"]
        
        # Re-verify baseline feasibility on high-level constraints
        # Create high-level reference sample (mapping binary to high-level)
        # For simplicity, if we have the reference solution in the builder, we can compare it
        # Let's reconstruct high-level variables from binary sample
        high_level_sample = {}
        for hl_var, bin_vars in varmap.items():
            # Estimate high level value: since we know the encodings, let's check
            # For simplicity, we can evaluate constraint lhs_bin directly on the binary sample
            pass
            
        # Decompose baseline energy
        obj_scale = penalty_info.get("objective_scale", 1.0)
        
        # To evaluate energy decomposition, we need the objective coefficients
        # But we can compute objective energy = total_energy - sum(penalty_i)
        decomp = evaluate_energy_decomposition(
            best_sol["sample"],
            linear,
            quadratic,
            instance.offset,
            constraints_info
        )
        
        baseline_report = ReferenceBaseline(
            sampler=best_sol["sampler"],
            energy=best_sol["energy"],
            objective_energy=decomp["objective_energy"],
            total_penalty=decomp["total_penalty"],
            penalty_energies=decomp["penalty_energies"],
            sample=best_sol["sample"]
        )
        
        # Determine verdict
        verdict, findings = audit_qubo(instance, obj_scale, emb_results)
        
        # Prepare InspectionReport
        report = InspectionReport(
            verdict=verdict,
            num_variables=n_vars,
            density=dens,
            dynamic_range_db=dr,
            findings=findings,
            embedding=emb_stats,
            baseline=baseline_report
        )
        
        # Generate markdown twin
        md_content = generate_markdown_report(report)
        
        # Determine where to write qubo-report.md
        # Write to parent of qubo_build_dir
        parent_dir = os.path.dirname(os.path.abspath(qubo_build_dir)) or "."
        report_path = os.path.join(parent_dir, "qubo-report.md")
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(md_content)
            
        # Write verification.json, baseline.json, energy_decomposition.csv to outputs/
        out_sub_dir = os.path.join(qubo_build_dir, "outputs")
        os.makedirs(out_sub_dir, exist_ok=True)
        
        with open(os.path.join(out_sub_dir, "verification.json"), "w", encoding="utf-8") as f:
            json.dump(report.model_dump(), f, indent=4)
            
        with open(os.path.join(out_sub_dir, "baseline.json"), "w", encoding="utf-8") as f:
            json.dump(solver_results, f, indent=4)
            
        # Write energy_decomposition.csv
        csv_path = os.path.join(out_sub_dir, "energy_decomposition.csv")
        with open(csv_path, "w", encoding="utf-8") as f:
            f.write("Constraint,Penalty Energy\n")
            f.write(f"Objective,{decomp['objective_energy']:.6f}\n")
            for c_name, val in decomp["penalty_energies"].items():
                f.write(f"{c_name},{val:.6f}\n")
                
        console.print(f"[green]Successfully completed inspection of {qubo_build_dir}[/green]")
        console.print(f"Verdict: {verdict}")
        console.print(f"Report written to: {report_path}")
        
    except Exception as e:
        err_console.print(f"[red]Error during inspection: {e}[/red]")
        raise typer.Exit(code=1)

@app.command()
def export(
    bqm_or_qubo_build: str,
    to: str = typer.Option(..., help="dimod, qplib, lp, or graphml")
):
    """Export QUBO instance to a foreign solver format."""
    to = to.lower()
    if to not in ("dimod", "qplib", "lp", "graphml"):
        err_console.print("[red]Error: --to must be one of: dimod, qplib, lp, graphml[/red]")
        raise typer.Exit(code=1)
        
    # We can load the instance from qubo_build directory
    if not os.path.isdir(bqm_or_qubo_build):
        err_console.print(f"[red]Error: '{bqm_or_qubo_build}' is not a valid build directory.[/red]")
        raise typer.Exit(code=1)
        
    try:
        constraints_path = os.path.join(bqm_or_qubo_build, "constraints.json")
        penalty_path = os.path.join(bqm_or_qubo_build, "penalty_regime.json")
        q_path = os.path.join(bqm_or_qubo_build, "Q.npz")
        
        with open(constraints_path, "r") as f:
            constraints_info = json.load(f)
        with open(penalty_path, "r") as f:
            penalty_info = json.load(f)
            
        Q_sparse = sp.load_npz(q_path)
        Q_dense = Q_sparse.toarray()
        binary_variables = penalty_info.get("binary_variables", [])
        
        linear = {}
        quadratic = {}
        for i, var in enumerate(binary_variables):
            linear[var] = float(Q_dense[i, i])
        for i, u in enumerate(binary_variables):
            for j in range(i + 1, len(binary_variables)):
                v = binary_variables[j]
                val = float(Q_dense[i, j])
                if abs(val) > 1e-9:
                    quadratic[(u, v)] = val
                    
        instance = QUBOInstance(
            linear=linear,
            quadratic=quadratic,
            offset=penalty_info.get("offset", 0.0),
            constraints_info=constraints_info
        )
        
        # Save output in the same build directory
        if to == "dimod":
            filepath = os.path.join(bqm_or_qubo_build, "bqm_export.dimod")
            export_dimod(instance, filepath)
        elif to == "qplib":
            filepath = os.path.join(bqm_or_qubo_build, "instance.qplib")
            export_qplib(instance, filepath)
        elif to == "lp":
            filepath = os.path.join(bqm_or_qubo_build, "instance.lp")
            export_lp(instance, filepath)
        elif to == "graphml":
            filepath = os.path.join(bqm_or_qubo_build, "interaction.graphml")
            export_graphml(instance, filepath)
            
        console.print(f"[green]Successfully exported to {to} format in: {filepath}[/green]")
    except Exception as e:
        err_console.print(f"[red]Error during export: {e}[/red]")
        raise typer.Exit(code=1)

@app.command()
def viz(
    q_npz: str,
    heatmap: bool = typer.Option(False, "--heatmap", help="Generate coefficient heatmap"),
    sparsity: bool = typer.Option(False, "--sparsity", help="Generate sparsity pattern plot"),
    constraint_graph: bool = typer.Option(False, "--constraint-graph", help="Generate interaction graph plot")
):
    """Visualize QUBO sparsity structure, heatmap, or interaction network."""
    if not os.path.exists(q_npz):
        err_console.print(f"[red]Error: Q.npz file '{q_npz}' does not exist.[/red]")
        raise typer.Exit(code=1)
        
    if not (heatmap or sparsity or constraint_graph):
        console.print("[yellow]No plot selected. Use --heatmap, --sparsity, or --constraint-graph[/yellow]")
        raise typer.Exit(code=0)
        
    try:
        Q_sparse = sp.load_npz(q_npz)
        Q_dense = Q_sparse.toarray()
        
        out_dir = os.path.dirname(os.path.abspath(q_npz))
        
        if heatmap:
            path = os.path.join(out_dir, "heatmap.png")
            plot_heatmap(Q_dense, path)
            console.print(f"[green]Saved heatmap plot to: {path}[/green]")
            
        if sparsity:
            path = os.path.join(out_dir, "sparsity.png")
            plot_sparsity(Q_dense, path)
            console.print(f"[green]Saved sparsity plot to: {path}[/green]")
            
        if constraint_graph:
            # Reconstruct variables/edges for graph plotting
            n = Q_dense.shape[0]
            binary_variables = [f"x_{i}" for i in range(n)]
            quadratic = {}
            for i in range(n):
                for j in range(i + 1, n):
                    val = float(Q_dense[i, j])
                    if abs(val) > 1e-9:
                        quadratic[(f"x_{i}", f"x_{j}")] = val
            path = os.path.join(out_dir, "constraint_graph.png")
            plot_constraint_graph(quadratic, binary_variables, path)
            console.print(f"[green]Saved constraint graph plot to: {path}[/green]")
            
    except Exception as e:
        err_console.print(f"[red]Error during visualization: {e}[/red]")
        raise typer.Exit(code=1)

@app.command()
def version():
    """Print the version of qtachyon."""
    console.print(f"qtachyon v{__version__}")

if __name__ == "__main__":
    app()
