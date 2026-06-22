from qtachyon.problems._base import QUBOProblem
from qtachyon.problems._registry import register, REGISTRY, generate_catalogue_markdown
from qtachyon.problems.eo_scheduling import EOScheduling
from qtachyon.problems.drone_inspection import DroneInspection
from qtachyon.problems.aeroelastic_modes import AeroelasticModes
from qtachyon.problems.sensor_placement import SensorPlacement
from qtachyon.problems.beam_steering import BeamSteering
from qtachyon.problems.formation_flying import FormationFlying
from qtachyon.problems.rcs_tracking import RCSTracking

__all__ = [
    "QUBOProblem",
    "register",
    "REGISTRY",
    "generate_catalogue_markdown",
    "EOScheduling",
    "DroneInspection",
    "AeroelasticModes",
    "SensorPlacement",
    "BeamSteering",
    "FormationFlying",
    "RCSTracking"
]
