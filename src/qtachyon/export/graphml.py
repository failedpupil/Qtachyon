import networkx as nx
from qtachyon.core.instance import QUBOInstance

def export_graphml(instance: QUBOInstance, filepath: str):
    """
    Export the QUBO interaction graph to GraphML format.
    Nodes represent binary variables (with bias attributes).
    Edges represent quadratic interactions (with weight/coupling attributes).
    """
    G = nx.Graph()
    
    # Add nodes with linear bias as attribute
    for var in instance.binary_variables:
        G.add_node(var, bias=float(instance.linear.get(var, 0.0)))
        
    # Add edges with quadratic coupling as weight attribute
    for (u, v), val in instance.quadratic.items():
        if abs(val) > 1e-9 and u != v:
            G.add_edge(u, v, weight=float(val))
            
    nx.write_graphml(G, filepath)
