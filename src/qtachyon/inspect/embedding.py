import networkx as nx
import minorminer
import dwave_networkx as dnx
from typing import Dict, Any, List, Tuple

def analyze_embedding_feasibility(
    quadratic_terms: Dict[Tuple[str, str], float],
    binary_variables: List[str],
    timeout: int = 5
) -> Dict[str, Any]:
    """
    Dry-run minor embedding check on Pegasus and Zephyr topologies.
    Does not connect to QPU. Returns embedding stats (max/avg chain length, success).
    """
    # Build source graph
    src_graph = nx.Graph()
    src_graph.add_nodes_from(binary_variables)
    for (u, v), val in quadratic_terms.items():
        if abs(val) > 1e-9 and u != v:
            src_graph.add_edge(u, v)
            
    source_edges = list(src_graph.edges)
    
    # Generate target topologies
    # Pegasus M=4 is a smaller grid of 264 qubits for fast dry-run
    # Zephyr M=2 has 336 qubits
    pegasus_graph = dnx.pegasus_graph(4)
    zephyr_graph = dnx.zephyr_graph(2)
    
    peg_edges = list(pegasus_graph.edges)
    zep_edges = list(zephyr_graph.edges)
    
    results = {}
    
    # Pegasus embedding
    try:
        peg_emb = minorminer.find_embedding(source_edges, peg_edges, timeout=timeout)
        if peg_emb:
            chain_lengths = [len(qubits) for qubits in peg_emb.values()]
            results["pegasus"] = {
                "success": True,
                "max_chain_length": max(chain_lengths) if chain_lengths else 0,
                "avg_chain_length": float(sum(chain_lengths) / len(chain_lengths)) if chain_lengths else 0.0,
                "qubits_used": sum(chain_lengths)
            }
        else:
            results["pegasus"] = {
                "success": False,
                "error": "Embedding failed or timed out"
            }
    except Exception as e:
        results["pegasus"] = {
            "success": False,
            "error": str(e)
        }
        
    # Zephyr embedding
    try:
        zep_emb = minorminer.find_embedding(source_edges, zep_edges, timeout=timeout)
        if zep_emb:
            chain_lengths = [len(qubits) for qubits in zep_emb.values()]
            results["zephyr"] = {
                "success": True,
                "max_chain_length": max(chain_lengths) if chain_lengths else 0,
                "avg_chain_length": float(sum(chain_lengths) / len(chain_lengths)) if chain_lengths else 0.0,
                "qubits_used": sum(chain_lengths)
            }
        else:
            results["zephyr"] = {
                "success": False,
                "error": "Embedding failed or timed out"
            }
    except Exception as e:
        results["zephyr"] = {
            "success": False,
            "error": str(e)
        }
        
    return results
