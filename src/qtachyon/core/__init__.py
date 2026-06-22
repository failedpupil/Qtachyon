from qtachyon.core.spec import ProblemSpec, ConstraintSpec, VariableSpec, ObjectiveSpec
from qtachyon.core.instance import QUBOInstance
from qtachyon.core.encoding import (
    encode_one_hot,
    encode_binary,
    encode_unary,
    encode_domain_wall
)
from qtachyon.core.penalty import (
    build_quadratic_slack,
    build_slack_free_exponential,
    build_slack_free_heaviside,
    build_augmented_lagrangian
)

__all__ = [
    "ProblemSpec",
    "ConstraintSpec",
    "VariableSpec",
    "ObjectiveSpec",
    "QUBOInstance",
    "encode_one_hot",
    "encode_binary",
    "encode_unary",
    "encode_domain_wall",
    "build_quadratic_slack",
    "build_slack_free_exponential",
    "build_slack_free_heaviside",
    "build_augmented_lagrangian"
]
