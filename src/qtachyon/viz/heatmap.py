import matplotlib.pyplot as plt
import numpy as np

def plot_heatmap(Q_matrix: np.ndarray, filepath: str):
    """Plot and save a heatmap of the QUBO Q-matrix."""
    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(Q_matrix, cmap="coolwarm", aspect="equal", interpolation="nearest")
    fig.colorbar(im, ax=ax, label="Bias / Coupling Coefficient")
    ax.set_title("QUBO Q-Matrix Coefficient Heatmap")
    ax.set_xlabel("Variable Index")
    ax.set_ylabel("Variable Index")
    plt.tight_layout()
    plt.savefig(filepath, dpi=300)
    plt.close()
