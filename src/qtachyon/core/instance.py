import numpy as np
import scipy.sparse as sp
import dimod
from typing import Dict, Tuple, List, Any

class QUBOInstance:
    def __init__(
        self,
        linear: Dict[str, float],
        quadratic: Dict[Tuple[str, str], float],
        offset: float = 0.0,
        variable_map: Dict[str, List[str]] = None,
        constraints_info: List[Dict[str, Any]] = None
    ):
        self.linear = linear
        # Ensure quadratic keys are ordered
        self.quadratic = {}
        for (u, v), val in quadratic.items():
            if u > v:
                u, v = v, u
            self.quadratic[(u, v)] = self.quadratic.get((u, v), 0.0) + val
        self.offset = offset
        self.variable_map = variable_map or {}
        self.constraints_info = constraints_info or []
        
        # Determine unique binary variables
        self.binary_variables = sorted(list(
            set(self.linear.keys()) | 
            set(u for u, v in self.quadratic.keys()) | 
            set(v for u, v in self.quadratic.keys())
        ))
        self.var_to_idx = {var: i for i, var in enumerate(self.binary_variables)}

    def to_bqm(self) -> dimod.BinaryQuadraticModel:
        """Convert the QUBO instance to a dimod BinaryQuadraticModel."""
        return dimod.BinaryQuadraticModel(self.linear, self.quadratic, self.offset, dimod.BINARY)

    def to_sparse(self, symmetric: bool = False) -> sp.coo_matrix:
        """Convert to a SciPy sparse matrix natively."""
        n = len(self.binary_variables)
        rows, cols, data = [], [], []
        
        # Populate linear terms on the diagonal
        for var, val in self.linear.items():
            idx = self.var_to_idx[var]
            rows.append(idx)
            cols.append(idx)
            data.append(val)
            
        # Populate quadratic terms
        for (u, v), val in self.quadratic.items():
            idx_u = self.var_to_idx[u]
            idx_v = self.var_to_idx[v]
            if symmetric:
                rows.extend([idx_u, idx_v])
                cols.extend([idx_v, idx_u])
                data.extend([val / 2.0, val / 2.0])
            else:
                # Upper triangular
                if idx_u > idx_v:
                    idx_u, idx_v = idx_v, idx_u
                rows.append(idx_u)
                cols.append(idx_v)
                data.append(val)
                
        # Sum duplicates handles overlapping keys if any existed, though they shouldn't
        Q = sp.coo_matrix((data, (rows, cols)), shape=(n, n))
        Q.sum_duplicates()
        return Q

    def to_numpy(self, symmetric: bool = False) -> np.ndarray:
        """Convert the QUBO instance to a 2D numpy matrix."""
        return self.to_sparse(symmetric=symmetric).toarray()
