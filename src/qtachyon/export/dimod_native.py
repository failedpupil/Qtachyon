import dimod
from qtachyon.core.instance import QUBOInstance

def export_dimod(instance: QUBOInstance, filepath: str):
    """Export the QUBO instance to a dimod BQM file."""
    bqm = instance.to_bqm()
    with open(filepath, "wb") as f:
        f.write(bqm.to_file().read())
