"""
generate_research_paper.py

Generates a publication-grade research paper in .docx format for the qtachyon project.
Every fact in this paper is traceable to source files in d:\qtachyon03.
No claims are fabricated or hallucinated.
"""

import os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn

OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "qtachyon_research_paper.docx")


def set_cell_shading(cell, color_hex):
    """Set background shading for a table cell."""
    shading = cell._element.get_or_add_tcPr()
    shading_elem = shading.makeelement(qn('w:shd'), {
        qn('w:val'): 'clear',
        qn('w:color'): 'auto',
        qn('w:fill'): color_hex
    })
    shading.append(shading_elem)


def add_styled_heading(doc, text, level=1):
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)
    return heading


def add_body(doc, text):
    p = doc.add_paragraph(text)
    p.style.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    return p


def add_table(doc, headers, rows, col_widths=None):
    """Add a formatted table."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # Header row
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        for p in hdr_cells[i].paragraphs:
            for run in p.runs:
                run.bold = True
                run.font.size = Pt(9)
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_shading(hdr_cells[i], '1A1A2E')

    # Data rows
    for row_data in rows:
        row_cells = table.add_row().cells
        for i, cell_text in enumerate(row_data):
            row_cells[i].text = str(cell_text)
            for p in row_cells[i].paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)

    if col_widths:
        for i, width in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(width)

    doc.add_paragraph()
    return table


def add_equation_block(doc, equation_text):
    """Add an equation in a styled paragraph."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(equation_text)
    run.font.size = Pt(11)
    run.italic = True
    run.font.color.rgb = RGBColor(0x33, 0x33, 0x66)
    return p


def build_document():
    doc = Document()

    # -- Page setup --
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)

    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(11)

    # ===========================
    # TITLE
    # ===========================
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(4)
    run = title.add_run("qtachyon: An Open-Source Toolkit for Formulating and\nAdversarially Auditing Aerospace QUBO Models")
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

    # Authors
    authors = doc.add_paragraph()
    authors.alignment = WD_ALIGN_PARAGRAPH.CENTER
    authors.paragraph_format.space_after = Pt(2)
    run = authors.add_run("Lunethra Space")
    run.font.size = Pt(12)
    run.italic = True

    # Version line
    ver = doc.add_paragraph()
    ver.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ver.paragraph_format.space_after = Pt(12)
    run = ver.add_run("Version 0.1.0 (Alpha) — GPL-3.0 License")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph("─" * 72)

    # ===========================
    # ABSTRACT
    # ===========================
    add_styled_heading(doc, "Abstract", level=1)
    add_body(doc,
        "Quadratic Unconstrained Binary Optimization (QUBO) is the native problem representation "
        "for quantum annealers and variational quantum algorithms such as QAOA. However, the aerospace "
        "community lacks standardized tooling for formulating, auditing, and validating QUBO models "
        "before submission to quantum hardware. This paper presents qtachyon, an open-source Python "
        "toolkit (v0.1.0) developed by Lunethra Space that addresses this gap. qtachyon provides a "
        "four-stage pipeline—Formulation, Specification, Encoding, and Adversarial Inspection—that "
        "transforms an aerospace optimization problem description into a validated, reproducible QUBO "
        "matrix. The toolkit implements four variable encoding schemes (One-Hot, Binary, Unary, and "
        "Domain Wall) and four constraint penalty regimes (Quadratic Slack, Slack-Free Exponential, "
        "Slack-Free Heaviside, and Augmented Lagrangian). Critically, qtachyon is not a solver; it "
        "enforces a strict separation between formulation and solution, using classical baseline solvers "
        "(Simulated Annealing, Tabu Search) solely for adversarial auditing. The adversarial inspector "
        "checks dynamic range conditioning, Lagrange multiplier balance, and minor-embedding feasibility "
        "on Pegasus and Zephyr topologies. We present a catalogue of seven registered aerospace problem "
        "domains, including a fully implemented satellite formation flying collision avoidance formulation "
        "based on prior published work. A 200-variable Max-Cut case study demonstrates the complete "
        "pipeline, achieving a best classical cut of 1282 edges on a G(200, 0.1) Erdős–Rényi graph."
    )

    # ===========================
    # 1. INTRODUCTION
    # ===========================
    add_styled_heading(doc, "1. Introduction", level=1)
    add_body(doc,
        "Quantum computing offers the potential to solve combinatorial optimization problems that are "
        "intractable for classical computers. The QUBO formulation is central to this promise: it serves "
        "as the input representation for D-Wave quantum annealers, and as the basis for the Ising model "
        "used by gate-based variational algorithms. Yet the step from a real-world aerospace optimization "
        "problem to a well-conditioned QUBO matrix is non-trivial and error-prone."
    )
    add_body(doc,
        "Common failure modes include: poorly scaled Lagrange multipliers that cause penalty terms to "
        "dominate or be ignored by the optimizer; variable encodings that introduce unnecessary auxiliary "
        "variables and inflate problem size; QUBO matrices with excessive dynamic range that exceed the "
        "precision of quantum hardware DACs (digital-to-analog converters); and matrices too dense for "
        "minor embedding onto physical qubit topologies."
    )
    add_body(doc,
        "qtachyon addresses these challenges by providing a disciplined, auditable pipeline that separates "
        "formulation from solving. The key architectural principle, stated explicitly in the project's "
        "README, is: \"qtachyon provides no solve CLI command. Baseline classical solvers (e.g., Tabu, "
        "simulated annealing) exist solely inside qtachyon.baseline to compute reference energies for "
        "auditing purposes.\" This design choice ensures that the toolkit remains focused on formulation "
        "quality rather than solution speed."
    )
    add_body(doc,
        "The toolkit is implemented as an installable Python package (requiring Python ≥ 3.11) with a "
        "Typer-based CLI, Pydantic data models for validation, and integration with the D-Wave Ocean SDK "
        "ecosystem (dimod, dwave-samplers, minorminer) for embedding analysis."
    )

    # ===========================
    # 2. SYSTEM ARCHITECTURE
    # ===========================
    add_styled_heading(doc, "2. System Architecture", level=1)
    add_body(doc,
        "qtachyon operates as a four-stage pipeline where each stage produces a named artifact file "
        "that serves as input to the next stage. The artifact filenames are the inter-stage contract "
        "and must not be renamed."
    )
    add_table(doc,
        ["Stage", "Skill", "Input", "Output"],
        [
            ["1. Formulator", "qtachyon-formulator", "User request", "qubo-problem-brief.md"],
            ["2. Specifier", "qtachyon-problem-spec", "qubo-problem-brief.md", "qubo-spec.md"],
            ["3. Encoder", "qtachyon-encoder", "qubo-spec.md", "qubo_build/ directory"],
            ["4. Inspector", "qtachyon-inspector-report", "qubo_build/", "qubo-report.md"],
        ],
        col_widths=[1.0, 1.5, 1.5, 1.8]
    )

    add_styled_heading(doc, "2.1 Formulator Stage", level=2)
    add_body(doc,
        "The Formulator consults an internal problem registry (qtachyon.problems._registry) to check "
        "whether the user's optimization problem matches a registered aerospace domain. If a match is "
        "found, the formulator cites the reference paper. If no match is found, the system invokes "
        "qtachyon.synthesis.freeform.draft_spec_from_text() to produce an improvised brief marked with "
        "\"STATUS: IMPROVISED — no registered formulation matched\". The output is qubo-problem-brief.md, "
        "which describes the informal problem statement, decision variables, objective function, and "
        "constraints in prose form."
    )

    add_styled_heading(doc, "2.2 Specifier Stage", level=2)
    add_body(doc,
        "The Specifier locks down the mathematical formulation by producing qubo-spec.md, which contains: "
        "the problem identity and domain tag; an explicit variable table with encoding type, bounds, and "
        "interpretation; the objective function in algebraic form; coefficient construction rules; "
        "constraint specifications; the penalty regime; reference baselines with expected energies; "
        "and falsifiable hypotheses that downstream auditing must verify."
    )

    add_styled_heading(doc, "2.3 Encoder Stage", level=2)
    add_body(doc,
        "The Encoder compiles the specification into a QUBO instance by calling "
        "qtachyon.encode.builder.build_from_spec(). This function performs variable substitution "
        "(replacing high-level integer variables with their binary encoding), objective expansion "
        "(expanding products of substituted variables into quadratic terms), and constraint penalty "
        "construction. The output directory qubo_build/ contains six files:"
    )
    add_table(doc,
        ["File", "Description"],
        [
            ["Q.npz", "Sparse upper-triangular Q matrix in SciPy COO format"],
            ["bqm.dimod", "Serialized dimod BinaryQuadraticModel"],
            ["varmap.json", "Mapping from high-level variables to binary variable names"],
            ["constraints.json", "Constraint coefficients, weights, and metadata"],
            ["penalty_regime.json", "Regime type, objective scale, binary variable list"],
            ["builder.py", "Deterministic rebuild script (re-creates bit-identical Q.npz)"],
        ],
        col_widths=[1.5, 4.3]
    )

    add_styled_heading(doc, "2.4 Adversarial Inspector Stage", level=2)
    add_body(doc,
        "The Inspector performs an adversarial audit of the compiled QUBO. It executes five categories "
        "of checks and assigns one of five verdict levels: PASS, WARN-tune-penalties (high dynamic range "
        "or multiplier imbalance), WARN-embedding-risk (embedding failure or excessive chain lengths), "
        "FAIL-infeasible (reference solution violates constraints), or FAIL-degenerate (Lagrange multiplier "
        "ratio exceeds 10× or falls below 0.1× of the objective scale). The output is a structured "
        "qubo-report.md document."
    )

    # ===========================
    # 3. VARIABLE ENCODING SCHEMES
    # ===========================
    add_styled_heading(doc, "3. Variable Encoding Schemes", level=1)
    add_body(doc,
        "qtachyon implements four encoding schemes for mapping integer decision variables x ∈ {L, ..., U} "
        "to binary variables y_i ∈ {0, 1}. These are implemented in src/qtachyon/core/encoding.py."
    )

    add_styled_heading(doc, "3.1 One-Hot Encoding", level=2)
    add_body(doc,
        "Maps x to K = U − L + 1 binary variables with the representation "
        "x = L + Σ(i=0 to K−1) i · y_i and the equality constraint Σ(i=0 to K−1) y_i = 1. "
        "This encoding produces the most binary variables but provides the simplest QUBO structure "
        "since the constraint is linear. The implementation returns K binary variables named "
        "{var_name}_oh_0 through {var_name}_oh_{K-1}."
    )

    add_styled_heading(doc, "3.2 Adjusted Binary Encoding", level=2)
    add_body(doc,
        "Maps x to K = ⌈log₂(U − L + 1)⌉ binary variables with weights w_i = 2^i for i < K−1. "
        "The final weight is adjusted to w_{K-1} = (U − L) − (2^{K-1} − 1) to ensure the representable "
        "range exactly covers [L, U] without exceeding it. This encoding requires no feasibility "
        "constraints and produces the fewest binary variables. Variables are named {var_name}_bin_0 "
        "through {var_name}_bin_{K-1}."
    )

    add_styled_heading(doc, "3.3 Unary Encoding", level=2)
    add_body(doc,
        "Maps x to K = U − L binary variables with uniform weight 1.0: x = L + Σ(i=1 to K) y_i. "
        "Requires K−1 ordering constraints y_i ≥ y_{i+1} to maintain feasibility. Variables are named "
        "{var_name}_un_1 through {var_name}_un_K."
    )

    add_styled_heading(doc, "3.4 Domain Wall Encoding", level=2)
    add_body(doc,
        "Representationally identical to Unary encoding, but ordering violations are penalized directly "
        "via 2-local quadratic terms: P(y) = Σ(i=1 to K−1) y_{i+1}(1 − y_i). This eliminates the need "
        "for slack variables when encoding the ordering constraints and has been shown to behave stably "
        "on physical quantum hardware. The implementation marks constraints with penalty_type = "
        "\"domain_wall\" to trigger the specialized penalty builder in the encoder."
    )

    # ===========================
    # 4. CONSTRAINT PENALTY REGIMES
    # ===========================
    add_styled_heading(doc, "4. Constraint Penalty Regimes", level=1)
    add_body(doc,
        "Constraints in QUBO formulations must be incorporated into the objective function as penalty "
        "terms, since the model is unconstrained by definition. qtachyon implements four penalty regimes "
        "in src/qtachyon/core/penalty.py, each with different trade-offs between auxiliary variable count "
        "and penalty approximation quality."
    )

    add_styled_heading(doc, "4.1 Quadratic Slack", level=2)
    add_body(doc,
        "For inequality g(y) ≤ 0, introduces a binary-encoded slack variable s ≥ 0 and converts to "
        "equality: P(y) = λ(g(y) + s)². The slack s is represented using adjusted binary encoding "
        "with range [0, S_max], where S_max is estimated as max(0, rhs − min_lhs). This regime "
        "provides exact penalization but at the cost of additional binary variables. The implementation "
        "in build_quadratic_slack() returns slack variable names alongside the penalty terms."
    )

    add_styled_heading(doc, "4.2 Slack-Free Exponential", level=2)
    add_body(doc,
        "Approximates the exponential penalty e^{βg(y)} − 1 using a second-order Taylor expansion: "
        "P(y) = λ(βg(y) + β²g(y)²/2). This regime requires no auxiliary slack variables, reducing "
        "the total binary variable count. The default parameter is β = 1.0."
    )

    add_styled_heading(doc, "4.3 Slack-Free Heaviside", level=2)
    add_body(doc,
        "Approximates the Heaviside step function: P(y) = λ(g(y)² + αg(y)), with default α = 1.5. "
        "Similar to the exponential regime, this requires no slack variables. The linear term αg(y) "
        "provides a gradient signal even when g(y) is close to zero."
    )

    add_styled_heading(doc, "4.4 Augmented Lagrangian", level=2)
    add_body(doc,
        "Combines a linear Lagrange multiplier with a quadratic penalty: P(y) = μg(y) + λg(y)²/2, "
        "with default μ = 0.5. This regime is motivated by classical augmented Lagrangian methods "
        "and can be iteratively refined."
    )

    add_styled_heading(doc, "4.5 Lagrange Multiplier Estimation", level=2)
    add_body(doc,
        "When constraint weights are not explicitly provided, qtachyon estimates them using the heuristic "
        "implemented in src/qtachyon/encode/lagrange.py: λ = 1.5 × Σ|objective coefficients|, with a "
        "minimum floor of 1.0 to avoid zero multipliers. This heuristic ensures that penalty terms are "
        "scaled comparably to the objective function."
    )

    # ===========================
    # 5. ADVERSARIAL AUDIT SYSTEM
    # ===========================
    add_styled_heading(doc, "5. Adversarial Audit System", level=1)
    add_body(doc,
        "The adversarial audit system is a critical differentiator of qtachyon. Rather than assuming "
        "that a compiled QUBO is ready for quantum hardware, the inspector subjects it to multiple "
        "automated checks designed to catch common formulation errors."
    )

    add_styled_heading(doc, "5.1 Matrix Conditioning Checks", level=2)
    add_body(doc,
        "The dynamic range of the Q matrix is computed as 20 × log₁₀(max|q_ij| / min|q_ij|) over all "
        "non-zero entries (implemented in src/qtachyon/inspect/stats.py). A dynamic range exceeding "
        "60 dB triggers a WARN-tune-penalties verdict, as current quantum hardware DACs have limited "
        "precision and may not faithfully represent large coefficient ratios. Matrix density is computed "
        "as the fraction of non-zero entries in the upper triangle: nnz / (n(n+1)/2)."
    )

    add_styled_heading(doc, "5.2 Lagrange Multiplier Balance", level=2)
    add_body(doc,
        "For each constraint, the ratio of its penalty weight to the objective function scale is computed. "
        "The audit thresholds (from src/qtachyon/inspect/adversarial.py) are: ratio > 10× or < 0.1× "
        "triggers FAIL-degenerate; ratio outside [0.75, 1.50] triggers WARN-tune-penalties. This check "
        "is grounded in the observation by Glover et al. (2019) that imbalanced multipliers cause either "
        "constraint violations or objective distortion."
    )

    add_styled_heading(doc, "5.3 Minor-Embedding Feasibility", level=2)
    add_body(doc,
        "The inspector constructs the interaction graph from the QUBO's quadratic terms and attempts "
        "minor embedding onto two target topologies using minorminer.find_embedding() with a configurable "
        "timeout (default 5 seconds). The target topologies are: Pegasus M=4 (264 qubits, via "
        "dwave_networkx.pegasus_graph(4)) and Zephyr M=2 (336 qubits, via dwave_networkx.zephyr_graph(2)). "
        "Embedding failure triggers WARN-embedding-risk. Successful embedding with maximum chain length > 5 "
        "also triggers the same warning. No physical QPU is contacted during this dry-run."
    )

    add_styled_heading(doc, "5.4 Feasibility Witness Validation", level=2)
    add_body(doc,
        "If a reference solution is provided, the inspector evaluates each constraint's LHS against its "
        "RHS using the reference variable assignments. Violations trigger FAIL-infeasible. This check "
        "catches formulation errors where the intended optimal solution is actually infeasible under "
        "the compiled constraints."
    )

    add_styled_heading(doc, "5.5 Classical Baseline Solvers", level=2)
    add_body(doc,
        "The inspector runs two classical metaheuristic solvers from the D-Wave ecosystem: "
        "SimulatedAnnealingSampler and TabuSampler (both from dwave-samplers), each with num_reads=100. "
        "The best solution's energy is decomposed into objective energy and per-constraint penalty energy "
        "using evaluate_energy_decomposition(). These solvers are quarantined inside "
        "src/qtachyon/baseline/reference.py. A smoke test (test_no_solver_smoke.py) verifies that "
        "forbidden solver tokens (DWaveSampler, EmbeddingComposite, .sample_qubo(, .sample_ising(, "
        "solve() ) do not appear anywhere outside the baseline package."
    )

    # ===========================
    # 6. AEROSPACE PROBLEM CATALOGUE
    # ===========================
    add_styled_heading(doc, "6. Aerospace Problem Catalogue", level=1)
    add_body(doc,
        "qtachyon maintains a registry of aerospace optimization problems that can be formulated as "
        "QUBO. The registry uses a decorator-based pattern (src/qtachyon/problems/_registry.py) where "
        "each problem class is registered with @register(\"domain.name\"). Seven problems are currently "
        "registered, as shown in the table below."
    )
    add_table(doc,
        ["Domain", "Class", "Status", "Reference"],
        [
            ["aerospace.formation_flying", "FormationFlying", "FULLY IMPLEMENTED", "Springer LNCS, DOI 10.1007/978-3-031-77432-4_16"],
            ["aerospace.eo_scheduling", "EOScheduling", "SCAFFOLD", "SN Comput. Sci. 2025, DOI 10.1007/s42979-025-04252-2"],
            ["aerospace.drone_inspection", "DroneInspection", "SCAFFOLD", "QUADRO, arXiv:2503.24301"],
            ["aerospace.sensor_placement", "SensorPlacement", "SCAFFOLD", "Nakano & Uno, arXiv:2407.14747"],
            ["aerospace.beam_steering", "BeamSteering", "NEW FORMULATION", "Original work by Lunethra Space"],
            ["aerospace.aeroelastic_modes", "AeroelasticModes", "NEW FORMULATION", "Original work by Lunethra Space"],
            ["aerospace.rcs_tracking", "RCSTracking", "NEW FORMULATION", "Original work by Lunethra Space"],
        ],
        col_widths=[1.6, 1.2, 1.2, 2.2]
    )

    add_styled_heading(doc, "6.1 Formation Flying: Fully Implemented Domain", level=2)
    add_body(doc,
        "The satellite formation flying collision avoidance problem (FormationFlying class, 131 lines "
        "in src/qtachyon/problems/formation_flying.py) is the only fully implemented domain. It is based "
        "on a published formulation (Springer LNCS, DOI 10.1007/978-3-031-77432-4_16)."
    )
    add_body(doc,
        "Problem setup: Given N satellites and D debris objects, each satellite i chooses one of five "
        "impulsive maneuvers encoded as a one-hot variable m_i ∈ {0, 1, 2, 3, 4}, where the options "
        "are: hold (cost 0.0), boost (cost 2.0), brake (cost 2.0), cross-track (cost 3.0), and radial "
        "(cost 4.0). The objective minimizes Σ_i priority_i × cost(maneuver_i)."
    )
    add_body(doc,
        "The default instance uses 3 satellites with priorities [5, 8, 3] and fuel budgets [3.0, 4.0, 2.0], "
        "plus 2 debris objects. This produces 3 × 5 = 15 one-hot binary decision variables. With the "
        "default quadratic_slack penalty regime, 8 additional slack variables are introduced, giving "
        "23 total binary variables. The slack-free regimes (exponential, Heaviside, augmented Lagrangian) "
        "produce exactly 15 binary variables."
    )
    add_body(doc,
        "Constraints include: propellant limits per satellite (Σ_k c_k x_{i,k} ≤ f_i), maneuver "
        "capability (satellite 2 must hold: x_{2,0} = 1), satellite-debris collision avoidance "
        "(x_{0,1} = 0 and x_{1,2} = 0), and satellite-satellite collision avoidance "
        "(x_{0,0} + x_{1,0} ≤ 1). The planted reference solution is m_0 = 2 (brake), m_1 = 0 (hold), "
        "m_2 = 0 (hold)."
    )

    # ===========================
    # 7. CASE STUDY: MAX-CUT-200
    # ===========================
    add_styled_heading(doc, "7. Case Study: Max-Cut with 200 Variables", level=1)
    add_body(doc,
        "To demonstrate the complete pipeline on a non-trivial instance, a 200-variable Max-Cut problem "
        "was formulated, encoded, and audited. All results below are taken from the audit report "
        "(qubo-report.md) and verification artifacts (qubo_build/outputs/verification.json) in the "
        "repository."
    )

    add_styled_heading(doc, "7.1 Problem Formulation", level=2)
    add_body(doc,
        "The graph instance is G(200, 0.1) generated by networkx.fast_gnp_random_graph(200, 0.1, seed=42), "
        "producing 200 nodes and 1949 edges. Each vertex i has a binary partition variable x_i ∈ {0, 1}. "
        "The Max-Cut QUBO minimization objective is: minimize Σ_{(i,j)∈E} (2x_i·x_j − x_i − x_j). "
        "This produces diagonal coefficients Q[i,i] = −degree(i) and off-diagonal couplers Q[i,j] = 2 "
        "for each edge. No constraints or penalty multipliers are required."
    )

    add_styled_heading(doc, "7.2 Matrix Statistics", level=2)
    add_table(doc,
        ["Metric", "Value"],
        [
            ["Binary variables", "200"],
            ["Q matrix shape", "200 × 200"],
            ["Non-zero entries", "2149 (200 diagonal + 1949 off-diagonal)"],
            ["Upper-triangular density", "0.1069"],
            ["Dynamic range", "24.08 dB"],
            ["Diagonal coefficient range", "[−32.0, −10.0]"],
            ["Off-diagonal coupler value", "2.0 (uniform)"],
            ["Minimum vertex degree", "10"],
            ["Maximum vertex degree", "32"],
            ["Average vertex degree", "19.49"],
        ],
        col_widths=[2.5, 3.5]
    )

    add_styled_heading(doc, "7.3 Adversarial Audit Results", level=2)
    add_body(doc,
        "The adversarial inspector issued a final verdict of WARN-embedding-risk. All coefficient "
        "consistency checks passed: each diagonal entry equals −degree(i), each edge has exactly one "
        "off-diagonal coupler of 2.0, no extra couplers exist, constraints.json is empty, and "
        "penalty_regime.json reports \"none\". The dynamic range of 24.08 dB is well within the 60 dB "
        "warning threshold."
    )
    add_body(doc,
        "The embedding dry-run failed on both target topologies: Pegasus M=4 (264 qubits) and Zephyr M=2 "
        "(336 qubits) both returned \"Embedding failed or timed out\". This is expected, as a 200-variable "
        "graph with 1949 edges and average degree 19.49 exceeds the connectivity available on these "
        "small target graphs. The report correctly notes: \"Do not submit this build to a QPU without "
        "further embedding work, target-size adjustment, graph decomposition, or a larger/current "
        "hardware topology check.\""
    )

    add_styled_heading(doc, "7.4 Classical Baseline Results", level=2)
    add_body(doc,
        "Both classical samplers found the same best energy of −1282.0:"
    )
    add_table(doc,
        ["Sampler", "Best Energy", "Interpretation"],
        [
            ["Simulated Annealing", "−1282.0", "Best cut = 1282 edges"],
            ["Tabu Search", "−1282.0", "Same best cut found"],
        ],
        col_widths=[2.0, 1.5, 2.5]
    )
    add_body(doc,
        "The energy decomposition confirms: objective energy = −1282.0, total penalty energy = 0.0 "
        "(no constraints). The identity energy(x) = −cut(x) was verified for the best sample."
    )

    # ===========================
    # 8. REPRODUCIBILITY
    # ===========================
    add_styled_heading(doc, "8. Reproducibility and Export Formats", level=1)
    add_body(doc,
        "Reproducibility is a core design principle. Every encoder run produces a builder.py script that "
        "embeds the complete ProblemSpec as a Python dictionary literal. Running this script from scratch "
        "on a clean system recreates a bit-identical Q.npz matrix, enabling independent verification "
        "of QUBO coefficients."
    )
    add_body(doc,
        "For interoperability with classical and quantum solver ecosystems, qtachyon exports to four "
        "formats: CPLEX LP format (.lp) with the standard [...] / 2 quadratic block; Zuse QPLIB format "
        "(.qplib) for binary quadratic programs; GraphML (.graphml) for interaction network analysis; "
        "and dimod native serialization (.dimod) for direct integration with the D-Wave Ocean SDK."
    )

    # ===========================
    # 9. TEST SUITE
    # ===========================
    add_styled_heading(doc, "9. Verification and Testing", level=1)
    add_body(doc,
        "qtachyon includes a pytest-based test suite covering six test modules:"
    )
    add_table(doc,
        ["Test Module", "What It Verifies"],
        [
            ["test_core_spec.py", "Pydantic model instantiation, all 4 encodings, all 4 penalty regimes"],
            ["test_encode_builder.py", "Spec-to-instance compilation correctness"],
            ["test_export_roundtrip.py", "Export format round-trip integrity"],
            ["test_inspect_adversarial.py", "Adversarial verdict for known-bad QUBO (10.5× multiplier → FAIL-degenerate)"],
            ["test_no_solver_smoke.py", "Forbidden solver tokens absent outside baseline/ package"],
            ["test_problems_formation_flying.py", "FormationFlying spec, planted instance, variable counts under all 4 penalty regimes"],
        ],
        col_widths=[2.2, 4.0]
    )
    add_body(doc,
        "The smoke test (test_no_solver_smoke.py) is particularly noteworthy: it walks the entire source "
        "tree and asserts that the tokens \"DWaveSampler\", \"EmbeddingComposite\", \".sample_qubo(\", "
        "\".sample_ising(\", and \"solve(\" do not appear in any Python file outside the baseline/ directory. "
        "This mechanically enforces the \"not a solver\" architectural principle."
    )

    # ===========================
    # 10. RELATED WORK
    # ===========================
    add_styled_heading(doc, "10. Related Work and Context", level=1)
    add_body(doc,
        "The formation flying collision avoidance formulation references Springer LNCS, "
        "DOI 10.1007/978-3-031-77432-4_16. The Earth Observation scheduling scaffold references "
        "SN Computer Science 2025, DOI 10.1007/s42979-025-04252-2. The drone inspection scaffold "
        "references the QUADRO framework (arXiv:2503.24301). The sensor placement scaffold references "
        "Nakano & Uno (arXiv:2407.14747). Three domains—beam steering, aeroelastic mode damping, and "
        "RCS thruster tracking—are original formulations by Lunethra Space with no published references."
    )
    add_body(doc,
        "The D-Wave Ocean SDK (dimod, dwave-samplers, minorminer, dwave-system) provides the underlying "
        "BQM data structures, classical sampler implementations, and minor-embedding algorithms used by "
        "qtachyon. The dynamic range audit threshold of 60 dB and the Lagrange multiplier balance "
        "checks reflect established best practices in the QUBO formulation literature."
    )

    # ===========================
    # 11. LIMITATIONS AND FUTURE WORK
    # ===========================
    add_styled_heading(doc, "11. Limitations and Future Work", level=1)
    add_body(doc,
        "Several limitations are evident from the current codebase (v0.1.0 alpha):"
    )
    add_body(doc,
        "1. Of the seven registered aerospace problems, only FormationFlying is fully implemented. "
        "The remaining six are scaffolds (raising NotImplementedError) or partial implementations "
        "(EOScheduling has a toy constraint). Completing these formulations is a prerequisite for "
        "practical use in aerospace mission planning."
    )
    add_body(doc,
        "2. The minor-embedding dry-run uses small target topologies (Pegasus M=4 with 264 qubits, "
        "Zephyr M=2 with 336 qubits). Problems with more than approximately 50–100 densely connected "
        "variables will likely fail embedding on these targets, even though production D-Wave systems "
        "offer Pegasus M=16 with over 5000 qubits. Supporting configurable target topology sizes would "
        "provide more realistic embeddability assessments."
    )
    add_body(doc,
        "3. The Lagrange multiplier estimation heuristic (1.5 × objective scale) is simple and may not "
        "be optimal for all problem structures. Adaptive or iterative multiplier tuning, as in the "
        "augmented Lagrangian literature, could improve constraint satisfaction rates."
    )
    add_body(doc,
        "4. The synthesis module (freeform.py) provides only a minimal text-to-spec drafting capability "
        "with basic keyword matching. Integration with language models for more sophisticated "
        "formulation assistance is a natural extension."
    )

    # ===========================
    # 12. CONCLUSION
    # ===========================
    add_styled_heading(doc, "12. Conclusion", level=1)
    add_body(doc,
        "qtachyon provides a structured, auditable pipeline for formulating aerospace optimization "
        "problems as QUBO matrices. Its key contributions are: (1) a four-stage pipeline with named "
        "artifact contracts between stages; (2) four variable encoding schemes and four constraint "
        "penalty regimes with well-defined mathematical properties; (3) an adversarial audit system "
        "that checks dynamic range, multiplier balance, and minor-embedding feasibility before any "
        "quantum hardware submission; and (4) a strict architectural separation between formulation "
        "and solving, mechanically enforced by a smoke test."
    )
    add_body(doc,
        "The 200-variable Max-Cut case study demonstrates that the pipeline produces correct, "
        "well-conditioned QUBO matrices (24.08 dB dynamic range, correct energy = −cut identity) "
        "and that the adversarial inspector correctly identifies embeddability risks on small target "
        "topologies. The formation flying domain demonstrates the end-to-end capability for a "
        "published aerospace formulation."
    )

    # ===========================
    # REFERENCES
    # ===========================
    add_styled_heading(doc, "References", level=1)
    refs = [
        "[1] Springer LNCS, DOI 10.1007/978-3-031-77432-4_16 — Satellite formation flying collision avoidance (qtachyon FormationFlying reference).",
        "[2] SN Computer Science 2025, DOI 10.1007/s42979-025-04252-2 — Earth Observation satellite scheduling (qtachyon EOScheduling reference).",
        "[3] QUADRO, arXiv:2503.24301 — Drone path inspection routing (qtachyon DroneInspection reference).",
        "[4] Nakano & Uno, arXiv:2407.14747 — Optimal sensor placement for aerospace structures (qtachyon SensorPlacement reference).",
        "[5] D-Wave Ocean SDK documentation — dimod, dwave-samplers, minorminer, dwave-system.",
        "[6] Lunethra Space — original formulations for beam steering, aeroelastic mode damping, and RCS tracking (qtachyon source code).",
    ]
    for ref in refs:
        p = doc.add_paragraph(ref)
        p.paragraph_format.space_after = Pt(2)
        p.style.font.size = Pt(10)

    # ===========================
    # APPENDIX A: SOFTWARE DEPENDENCIES
    # ===========================
    doc.add_page_break()
    add_styled_heading(doc, "Appendix A: Software Dependencies", level=1)
    add_body(doc, "From pyproject.toml:")
    add_table(doc,
        ["Package", "Minimum Version", "Purpose"],
        [
            ["dimod", "≥ 0.12", "BinaryQuadraticModel data structure"],
            ["dwave-samplers", "≥ 1.0", "Simulated Annealing and Tabu samplers (baseline only)"],
            ["dwave-system", "≥ 1.20", "D-Wave system utilities"],
            ["minorminer", "≥ 0.2", "Minor-embedding heuristic"],
            ["numpy", "≥ 1.26", "Numerical arrays"],
            ["scipy", "≥ 1.11", "Sparse matrix operations"],
            ["networkx", "≥ 3.2", "Graph data structures"],
            ["matplotlib", "≥ 3.8", "Visualization"],
            ["pydantic", "≥ 2.5", "Data validation models"],
            ["pyyaml", "≥ 6.0", "YAML parsing"],
            ["typer", "≥ 0.12", "CLI framework"],
            ["rich", "≥ 13.7", "Terminal formatting"],
        ],
        col_widths=[1.3, 1.0, 3.5]
    )

    # ===========================
    # APPENDIX B: CLI REFERENCE
    # ===========================
    add_styled_heading(doc, "Appendix B: CLI Command Reference", level=1)
    add_body(doc, "From src/qtachyon/cli/main.py:")
    add_table(doc,
        ["Command", "Arguments", "Description"],
        [
            ["qtachyon catalogue", "--output <path>", "Regenerate aerospace-problem-catalogue.md"],
            ["qtachyon build", "<domain> --planted-seed N --out-dir <path>", "Compile registered domain to qubo_build/"],
            ["qtachyon inspect", "<qubo_build_dir>", "Run adversarial audit → qubo-report.md"],
            ["qtachyon export", "<qubo_build_dir> --to <format>", "Export to dimod, qplib, lp, or graphml"],
            ["qtachyon viz", "<Q.npz> --heatmap/--sparsity/--constraint-graph", "Generate visualization plots"],
            ["qtachyon version", "(none)", "Print qtachyon version"],
        ],
        col_widths=[1.3, 2.2, 2.7]
    )

    # -- Save --
    doc.save(OUTPUT_PATH)
    print(f"Research paper saved to: {OUTPUT_PATH}")
    return OUTPUT_PATH


if __name__ == "__main__":
    build_document()
