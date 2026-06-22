import numpy as np
import math

def nnz(Q_matrix: np.ndarray) -> int:
    """Return the number of non-zero entries in the Q matrix."""
    return int(np.count_nonzero(Q_matrix))

def density(Q_matrix: np.ndarray) -> float:
    """
    Return the density of the Q matrix (fraction of non-zero entries).
    For upper-triangular, we divide by the number of elements in the upper triangle.
    """
    n = Q_matrix.shape[0]
    if n == 0:
        return 0.0
    total_elements = (n * (n + 1)) // 2
    # Count non-zero elements in upper triangle
    upper_indices = np.triu_indices(n)
    nz = np.count_nonzero(Q_matrix[upper_indices])
    return float(nz / total_elements)

def dynamic_range_db(Q_matrix: np.ndarray) -> float:
    """
    Return the dynamic range in decibels (dB) of the non-zero elements in Q.
    20 * log10(max_abs / min_abs)
    """
    abs_vals = np.abs(Q_matrix)
    non_zero_vals = abs_vals[abs_vals > 0.0]
    if len(non_zero_vals) == 0:
        return 0.0
    
    max_val = np.max(non_zero_vals)
    min_val = np.min(non_zero_vals)
    
    if min_val == 0.0 or max_val == min_val:
        return 0.0
        
    ratio = max_val / min_val
    return float(20.0 * math.log10(ratio))
