"""Square motion test."""

import math

from software.motion_tests.motion_test import (
    ORIENTATION_PARAM,
    SPEED_PARAM,
    MotionTest,
    MotionTestParam,
    clamp_angular_speed,
    validate_positive,
)

SIZE_PARAM = MotionTestParam(
    name="size",
    type=float,
    default=1.0,
    help="Edge length of the square in meters.",
    validate=validate_positive,
)

TURN_SPEED_PARAM = MotionTestParam(
    name="turn_speed",
    type=float,
    default=2.0,
    help="In-place turn speed in rad/s used at corners when facing.",
    normalize=clamp_angular_speed,
)


class SquareMotionTest(MotionTest):
    """Drive the robot in a square."""

    name = "square"
    help = "Drive the robot in a square."

    @classmethod
    def parameters(cls) -> list[MotionTestParam]:
        return [SPEED_PARAM, ORIENTATION_PARAM, SIZE_PARAM, TURN_SPEED_PARAM]

    def velocity(self, t: float) -> tuple[float, float, float]:
        edge_time = self.size / self.speed

        if self.orientation == "facing":
            turn_time = (math.pi / 2.0) / self.turn_speed
            segment_time = edge_time + turn_time
            phase = t % (4 * segment_time)
            segment = int(phase // segment_time)
            within_segment = phase - segment * segment_time
            if within_segment < edge_time:
                return self.speed, 0.0, 0.0  # driving an edge
            return 0.0, 0.0, self.turn_speed  # turning in place at a corner

        # Fixed orientation: strafe along each edge without rotating.
        phase = t % (4 * edge_time)
        edge = int(phase // edge_time)
        velocities = [
            (self.speed, 0.0),
            (0.0, self.speed),
            (-self.speed, 0.0),
            (0.0, -self.speed),
        ]
        vx, vy = velocities[edge % 4]
        return vx, vy, 0.0

    def describe(self) -> str:
        return (
            f"square ({self.orientation} orientation) at {self.speed:.2f} m/s "
            f"with edge length {self.size:.2f} m"
        )


def test_square_motion(motion_test_runner):
    """Drive the robot in a square (field test, launched from the main PC)."""
    motion_test_runner.run(SquareMotionTest)


if __name__ == "__main__":
    from software.gameplay_tests.util import pytest_main

    pytest_main(__file__)
