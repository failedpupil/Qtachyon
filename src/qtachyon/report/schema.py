from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class EmbeddingStats(BaseModel):
    success: bool
    max_chain_length: int = 0
    avg_chain_length: float = 0.0
    qubits_used: int = 0
    error: Optional[str] = None

class ReferenceBaseline(BaseModel):
    sampler: str
    energy: float
    objective_energy: float
    total_penalty: float
    penalty_energies: Dict[str, float] = Field(default_factory=dict)
    sample: Dict[str, int] = Field(default_factory=dict)

class InspectionReport(BaseModel):
    verdict: str = Field(..., description="PASS, WARN-tune-penalties, WARN-embedding-risk, FAIL-infeasible, FAIL-degenerate")
    num_variables: int
    density: float
    dynamic_range_db: float
    findings: List[str] = Field(default_factory=list)
    embedding: Dict[str, EmbeddingStats] = Field(default_factory=dict)
    baseline: Optional[ReferenceBaseline] = None
