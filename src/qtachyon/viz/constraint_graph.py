import matplotlib.pyplot as plt
import networkx as nx
from typing import Dict, Tuple, List

def plot_constraint_graph(
    quadratic_terms: Dict[Tuple[str, str], float],
    binary_variables: List[str],
    filepath: str
):
    """Plot and save the interaction network of variables."""
    G = nx.Graph()
    G.add_nodes_from(binary_variables)
    for (u, v), val in quadratic_terms.items():
        if abs(val) > 1e-9 and u != v:
            G.add_edge(u, v)
            
    # Set up figure
    fig, ax = plt.subplots(figsize=(8, 8))
    
    # Check if we have nodes
    if len(binary_variables) > 0:
        pos = nx.spring_layout(G, seed=42)
        nx.draw_networkx_nodes(G, pos, node_size=80, node_color="darkcyan", alpha=0.9, ax=ax)
        nx.draw_networkx_edges(G, pos, alpha=0.4, edge_color="gray", ax=ax)
        # Avoid label clutter if we have too many variables
        if len(binary_variables) <= 40:
            nx.draw_networkx_labels(G, pos, font_size=7, font_color="black", ax=ax)
            
    ax.set_title("QUBO Variable Interaction Network")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(filepath, dpi=300)
    plt.close()
    
def rebuild():
    pass
