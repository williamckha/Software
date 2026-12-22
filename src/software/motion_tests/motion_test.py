"""Base classes for defining open-loop robot motion tests.

A motion test drives a robot along a predetermined trajectory by computing the
command velocity at each point in time. Each test is a self-contained unit that
declares its own configurable parameters, which the CLI uses to generate its
command-line arguments.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable, ClassVar, Optional, Sequence

from software.embedded.constants.py_constants import (
    ROBOT_MAX_ANG_SPEED_RAD_PER_S,
    ROBOT_MAX_SPEED_M_PER_S,
)


def clamp_speed(value: float) -> float:
    """Clamp a linear speed to the robot's achievable range."""
    return max(0.0, min(ROBOT_MAX_SPEED_M_PER_S, value))


def clamp_angular_speed(value: float) -> float:
    """Clamp an angular speed to the robot's achievable range."""
    return max(0.0, min(ROBOT_MAX_ANG_SPEED_RAD_PER_S, value))


def validate_positive(value: float) -> Optional[str]:
    """Return an error string unless ``value`` is strictly positive."""
    return None if value > 0 else "must be positive"


@dataclass(frozen=True)
class MotionTestParam:
    """Declares one configurable parameter of a motion test.

    The declaration is the single source of truth for the parameter: it drives
    both the generated command-line argument and its documentation.
    """

    #: Name of the parameter; also used as the (underscore-form) CLI flag.
    name: str
    #: Callable used by argparse to convert the string argument to a value.
    type: Callable[[str], Any]
    #: Default value used when the flag is not provided.
    default: Any
    #: Help text shown for the flag.
    help: str
    #: Optional set of allowed values.
    choices: Optional[Sequence[Any]] = None
    #: Optional callable that transforms the parsed value (e.g. clamping).
    normalize: Optional[Callable[[Any], Any]] = None
    #: Optional callable that returns an error string for an invalid value.
    validate: Optional[Callable[[Any], Optional[str]]] = None


# Parameters shared by multiple tests.
SPEED_PARAM = MotionTestParam(
    name="speed",
    type=float,
    default=0.5,
    help=f"Linear speed in m/s (clamped to [0, {ROBOT_MAX_SPEED_M_PER_S}]).",
    normalize=clamp_speed,
)

ORIENTATION_PARAM = MotionTestParam(
    name="orientation",
    type=str,
    default="facing",
    help=(
        "Whether the robot faces its direction of travel (facing) or keeps a "
        "fixed orientation while strafing (fixed)."
    ),
    choices=("facing", "fixed"),
)

#: Common run parameter applied to every test by the CLI.
DURATION_PARAM = MotionTestParam(
    name="duration",
    type=float,
    default=30.0,
    help="Total time to drive in seconds.",
    validate=validate_positive,
)


class MotionTest(ABC):
    """A predetermined open-loop trajectory the robot can be driven along.

    Subclasses declare the parameters that configure them via
    :meth:`parameters`, and compute the commanded local velocity at time ``t``
    via :meth:`velocity`.
    """

    #: Identifier used to select this test on the command line.
    name: ClassVar[str]

    #: Short description shown next to the command in the CLI help.
    help: ClassVar[str] = ""

    def __init__(self, **params: Any) -> None:
        for param in self.parameters():
            setattr(self, param.name, params[param.name])

    @classmethod
    @abstractmethod
    def parameters(cls) -> list[MotionTestParam]:
        """Return the configurable parameters for this test."""

    @abstractmethod
    def velocity(self, t: float) -> tuple[float, float, float]:
        """Return ``(vx, vy, angular_velocity)`` at elapsed time ``t`` seconds.

        ``vx``/``vy`` are in the robot's local frame (+x forward, +y left) and
        ``angular_velocity`` is positive for counter-clockwise rotation.
        """

    def warnings(self) -> list[str]:
        """Return any warnings to surface before starting the test."""
        return []

    def describe(self) -> str:
        """Return a short human-readable summary of the configured test."""
        return self.name
