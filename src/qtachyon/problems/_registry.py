import os
from typing import Dict, Type
from qtachyon.problems._base import QUBOProblem

REGISTRY: Dict[str, Type[QUBOProblem]] = {}

def register(domain_name: str):
    """Decorator to register a QUBO problem domain."""
    def decorator(cls: Type[QUBOProblem]):
        REGISTRY[domain_name] = cls
        cls.domain_name = domain_name
        return cls
    return decorator

def generate_catalogue_markdown(output_path: str):
    """
    Generate docs/aerospace-problem-catalogue.md from the registered problems.
    Cites references and whether they are scaffolds or fully implemented.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, "w") as f:
        f.write("# Aerospace Problem Catalogue\n\n")
        f.write("This catalogue is auto-generated from the registered QUBO problem formulations in qtachyon.\n\n")
        f.write("| Domain | Class Name | Status / Reference |\n")
        f.write("|---|---|---|\n")
        
        for name in sorted(REGISTRY.keys()):
            cls = REGISTRY[name]
            doc = cls.__doc__ or "No description provided."
            # Get first line of docstring
            first_line = doc.strip().split("\n")[0]
            f.write(f"| `{name}` | `{cls.__name__}` | {first_line} |\n")
            
        f.write("\n## Problem Details\n\n")
        for name in sorted(REGISTRY.keys()):
            cls = REGISTRY[name]
            doc = cls.__doc__ or "No description."
            f.write(f"### `{name}` — {cls.__name__}\n\n")
            f.write(f"```text\n{doc.strip()}\n```\n\n")
            f.write("---\n\n")
