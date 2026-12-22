"""Circle motion test."""

import math

from software.embedded.constants.py_constants import ROBOT_MAX_ANG_SPEED_RAD_PER_S
from software.motion_tests.motion_test import (
    ORIENTATION_PARAM,
    SPEED_PARAM,
    MotionTest,
    MotionTestParam,
    validate_positive,
)

RADIUS_PARAM = MotionTestParam(
    name="radius",
    type=float,
    default=1.0,
    help="Radius of the circle in meters.",
    validate=validate_positive,
)


class CircleMotionTest(MotionTest):
    """Drive the robot in a circle."""

    name = "circle"
    help = "Drive the robot in a circle."

    @classmethod
    def parameters(cls) -> list[MotionTestParam]:
        return [SPEED_PARAM, ORIENTATION_PARAM, RADIUS_PARAM]

    def velocity(self, t: float) -> tuple[float, float, float]:
        angular_rate = self.speed / self.radius
        if self.orientation == "facing":
            # Drive forward while rotating so the robot always faces the
            # direction of travel (tangent to the circle).
            return self.speed, 0.0, angular_rate
        # Fixed orientation: the local velocity vector rotates around the robot
        # so it strafes its way around the circle without turning.
        return (
            self.speed * math.cos(angular_rate * t),
            self.speed * math.sin(angular_rate * t),
            0.0,
        )

    def warnings(self) -> list[str]:
        if self.orientation != "facing":
            return []
        angular_rate = self.speed / self.radius
        if angular_rate > ROBOT_MAX_ANG_SPEED_RAD_PER_S:
            return [
                f"circle of radius {self.radius:.2f} m at {self.speed:.2f} m/s "
                f"requires {angular_rate:.2f} rad/s, above the robot max of "
                f"{ROBOT_MAX_ANG_SPEED_RAD_PER_S:.2f} rad/s; the robot will "
                "not trace the requested radius"
            ]
        return []

    def describe(self) -> str:
        return (
            f"circle ({self.orientation} orientation) at {self.speed:.2f} m/s "
            f"with radius {self.radius:.2f} m"
        )


def test_circle_motion(motion_test_runner):
    """Drive the robot in a circle (field test, launched from the main PC)."""
    motion_test_runner.run(CircleMotionTest)


if __name__ == "__main__":
    from software.gameplay_tests.util import pytest_main

    pytest_main(__file__)
