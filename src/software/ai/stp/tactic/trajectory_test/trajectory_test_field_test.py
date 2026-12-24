import math

import proto.import_all_protos as protos
import pytest
import software.python_bindings as tbots_cpp
from proto.message_translation.tbots_protobuf import create_world_state
from software.gameplay_tests.util import pytest_main
from software.gameplay_tests.validation.robot_at_position import (
    RobotEventuallyAtPosition,
)


@pytest.mark.parametrize("radius", [0.5, 1.0])
def test_circle_trajectory(radius, gameplay_test_runner):
    """The robot traces a circle and reaches the opposite side."""
    robot_id = 0
    center = tbots_cpp.Point(0, 0)

    def setup():
        gameplay_test_runner.set_world_state(
            create_world_state(
                blue_robot_locations=[tbots_cpp.Point(radius, 0)],
                yellow_robot_locations=[],
                ball_location=tbots_cpp.Point(3, 3),
                ball_velocity=tbots_cpp.Vector(0, 0),
            )
        )

        tactic = protos.CircleTrajectoryTactic(
            center=tbots_cpp.createPointProto(center),
            radius_meters=radius,
            num_segments=36,
        )
        gameplay_test_runner.set_tactics(blue_tactics={robot_id: tactic})

    gameplay_test_runner.run_test(
        setup=setup,
        test_timeout_s=10,
        eventually_validation_sequence_set=[
            [
                RobotEventuallyAtPosition(
                    robot_id, tbots_cpp.Point(-radius, 0), threshold=0.15
                ),
            ],
        ],
    )


@pytest.mark.parametrize("side_length", [1.0, 2.0])
def test_square_trajectory(side_length, gameplay_test_runner):
    """The robot traces a square and reaches the opposite corner."""
    robot_id = 0
    center = tbots_cpp.Point(0, 0)

    def setup():
        half = side_length / 2
        gameplay_test_runner.set_world_state(
            create_world_state(
                blue_robot_locations=[tbots_cpp.Point(-half, -half)],
                yellow_robot_locations=[],
                ball_location=tbots_cpp.Point(3, 3),
                ball_velocity=tbots_cpp.Vector(0, 0),
            )
        )

        tactic = protos.SquareTrajectoryTactic(
            center=tbots_cpp.createPointProto(center),
            side_length_meters=side_length,
        )
        gameplay_test_runner.set_tactics(blue_tactics={robot_id: tactic})

    gameplay_test_runner.run_test(
        setup=setup,
        test_timeout_s=10,
        eventually_validation_sequence_set=[
            [
                RobotEventuallyAtPosition(
                    robot_id,
                    tbots_cpp.Point(side_length / 2, side_length / 2),
                    threshold=0.15,
                ),
            ],
        ],
    )


@pytest.mark.parametrize("outer_radius", [0.75, 1.0])
def test_star_trajectory(outer_radius, gameplay_test_runner):
    """The robot traces a 5-pointed star and reaches a far outer vertex."""
    robot_id = 0
    center = tbots_cpp.Point(0, 0)
    inner_radius = outer_radius / 2

    # Outer vertex at angle 144 degrees (two points over from the start vertex at 0).
    target = tbots_cpp.Point(
        outer_radius * math.cos(math.radians(144)),
        outer_radius * math.sin(math.radians(144)),
    )

    def setup():
        gameplay_test_runner.set_world_state(
            create_world_state(
                blue_robot_locations=[tbots_cpp.Point(outer_radius, 0)],
                yellow_robot_locations=[],
                ball_location=tbots_cpp.Point(3, 3),
                ball_velocity=tbots_cpp.Vector(0, 0),
            )
        )

        tactic = protos.StarTrajectoryTactic(
            center=tbots_cpp.createPointProto(center),
            outer_radius_meters=outer_radius,
            inner_radius_meters=inner_radius,
            num_points=5,
        )
        gameplay_test_runner.set_tactics(blue_tactics={robot_id: tactic})

    gameplay_test_runner.run_test(
        setup=setup,
        test_timeout_s=10,
        eventually_validation_sequence_set=[
            [RobotEventuallyAtPosition(robot_id, target, threshold=0.15)],
        ],
    )


if __name__ == "__main__":
    pytest_main(__file__)
