import matplotlib.pyplot as plt
import numpy as np

def plot_sparsity(Q_matrix: np.ndarray, filepath: str):
    """Plot and save the sparsity structure (non-zero entries) of the Q-matrix."""
    fig, ax = plt.subplots(figsize=(6, 6))
    # ax.spy plots the sparsity pattern of a 2D array
    ax.spy(Q_matrix, precision=1e-9, markersize=1.5, color="indigo")
    ax.set_title("QUBO Q-Matrix Sparsity Pattern")
    ax.set_xlabel("Variable Index")
    ax.set_ylabel("Variable Index")
    plt.tight_layout()
    plt.savefig(filepath, dpi=300)
    plt.close()
