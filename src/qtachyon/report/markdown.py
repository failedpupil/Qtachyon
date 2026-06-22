from qtachyon.report.schema import InspectionReport

def _get_suitability_grade(density: float, dynamic_range: float) -> str:
    # A fun "market-ready" metric.
    # High dynamic range (>60dB) or very high density (>0.5) is bad for QPU.
    score = 100
    if density > 0.5: score -= 30
    elif density > 0.2: score -= 10
    if dynamic_range > 60: score -= 40
    elif dynamic_range > 40: score -= 20
    
    if score >= 90: return "A+ (Excellent QPU Feasibility)"
    if score >= 70: return "B (Good, may require scaling)"
    if score >= 50: return "C (Borderline, high chain-break risk)"
    return "F (Classical Solver Only)"

def generate_markdown_report(report: InspectionReport) -> str:
    """
    Format the InspectionReport into a stunning, market-ready markdown document.
    """
    lines = []
    lines.append("# 🚀 QTACHYON ADVERSARIAL AUDIT REPORT")
    lines.append("---")
    
    # Verdict Alert
    if report.verdict == "PASS":
        lines.append("> [!TIP]")
        lines.append(f"> **VERDICT: {report.verdict}**  ")
        lines.append("> The QUBO matrix is mathematically sound and hardware-ready.")
    elif "WARN" in report.verdict:
        lines.append("> [!WARNING]")
        lines.append(f"> **VERDICT: {report.verdict}**  ")
        lines.append("> The matrix passed but has potential scaling or embedding risks.")
    else:
        lines.append("> [!CRITICAL]")
        lines.append(f"> **VERDICT: {report.verdict}**  ")
        lines.append("> The matrix failed the adversarial audit and should not be submitted to a QPU.")
    lines.append("")
    
    lines.append("## 📊 1. Matrix Statistics & Suitability")
    grade = _get_suitability_grade(report.density, report.dynamic_range_db)
    lines.append(f"**Hardware Suitability Grade:** `{grade}`\n")
    
    lines.append("| Metric | Value | Threshold Status |")
    lines.append("|---|---|---|")
    lines.append(f"| Binary Variables | **{report.num_variables}** | - |")
    
    density_status = "✅ Sparsity preserved" if report.density < 0.3 else "⚠️ Dense"
    lines.append(f"| Matrix Density | **{report.density:.4f}** | {density_status} |")
    
    dr_status = "✅ Within DAC limits" if report.dynamic_range_db <= 50 else "⚠️ Exceeds QPU fidelity"
    lines.append(f"| Dynamic Range (dB) | **{report.dynamic_range_db:.2f} dB** | {dr_status} |")
    lines.append("")
    
    lines.append("## 🕵️ 2. Audit Findings")
    if report.findings:
        for finding in report.findings:
            lines.append(f"- 🚩 {finding}")
    else:
        lines.append("> [!NOTE]")
        lines.append("> No adversarial flaws or degenerate scaling detected. All checks passed.")
    lines.append("")
    
    lines.append("## 🕸️ 3. Minor-Embedding Feasibility (Dry-Run)")
    for topo, stats in report.embedding.items():
        lines.append(f"### Target Topology: `{topo.upper()}`")
        if stats.success:
            lines.append("- **Status:** ✅ Routable")
            lines.append(f"- **Max Chain Length:** {stats.max_chain_length} physical qubits")
            lines.append(f"- **Avg Chain Length:** {stats.avg_chain_length:.2f} physical qubits")
            lines.append(f"- **Total Physical Qubits Required:** {stats.qubits_used}")
        else:
            lines.append("- **Status:** ❌ Routing Failed")
            lines.append(f"- **Error Details:** {stats.error}")
        lines.append("")
        
    if report.baseline:
        base = report.baseline
        lines.append("## 🏆 4. Reference Solver Baseline (Classical)")
        lines.append(f"A validation run was performed using the `{base.sampler}` classical sampler to establish ground-truth expected energy.")
        lines.append("")
        
        lines.append("### Energy Decomposition")
        lines.append("```yaml")
        lines.append(f"Total Lowest Energy: {base.energy:.6f}")
        lines.append(f"  ├── Objective Contribution: {base.objective_energy:.6f}")
        lines.append(f"  └── Total Penalty Violation: {base.total_penalty:.6f}")
        lines.append("```")
        lines.append("")
        
        if base.penalty_energies:
            lines.append("### Constraint Penalty Breakdown")
            lines.append("| Constraint | Penalty Incurred | Status |")
            lines.append("|---|---|---|")
            for c_name, val in base.penalty_energies.items():
                status = "✅ Satisfied" if val < 1e-5 else "❌ Violated"
                lines.append(f"| `{c_name}` | {val:.6f} | {status} |")
            lines.append("")
            
        lines.append("### Optimal Variable Configuration")
        lines.append("<details>")
        lines.append("<summary>Click to view the optimal binary assignment</summary>")
        lines.append("")
        lines.append("```json")
        import json
        lines.append(json.dumps(base.sample, indent=2))
        lines.append("```")
        lines.append("</details>")
        lines.append("")
        
    return "\n".join(lines)
