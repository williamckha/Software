"""Unit tests for the motion test definitions."""

import math

import pytest
from software.embedded.constants.py_constants import ROBOT_MAX_SPEED_M_PER_S

from software.gameplay_tests.motion.args import build_motion_parser, resolve_motion_test
from software.gameplay_tests.motion.circle_motion_test import CircleMotionTest
from software.gameplay_tests.motion.motion_test import clamp_speed
from software.gameplay_tests.motion.registry import MOTION_TESTS
from software.gameplay_tests.motion.square_motion_test import SquareMotionTest


def assert_velocity_close(actual, expected, tol=1e-9):
    assert len(actual) == len(expected) == 3
    for a, e in zip(actual, expected):
        assert math.isclose(a, e, abs_tol=tol), f"{actual} != {expected}"


def test_registry_contains_circle_and_square():
    assert MOTION_TESTS == {
        "circle": CircleMotionTest,
        "square": SquareMotionTest,
    }


def test_circle_facing_faces_direction_of_travel():
    test = CircleMotionTest(speed=0.5, orientation="facing", radius=1.0)
    for t in (0.0, 0.3, 1.7):
        assert_velocity_close(test.velocity(t), (0.5, 0.0, 0.5))


def test_circle_fixed_strafes_around_the_circle():
    test = CircleMotionTest(speed=0.5, orientation="fixed", radius=1.0)
    # angular rate = speed / radius = 0.5 rad/s
    assert_velocity_close(test.velocity(0.0), (0.5, 0.0, 0.0))
    # After the circle's angular phase reaches pi/2 (t = pi), the local
    # velocity vector has rotated from forward to point left.
    assert_velocity_close(test.velocity(math.pi), (0.0, 0.5, 0.0))


def test_square_fixed_strafes_along_edges():
    test = SquareMotionTest(speed=1.0, orientation="fixed", size=2.0, turn_speed=2.0)
    # edge_time = 2 s per edge; velocities cycle forward, left, backward, right.
    assert_velocity_close(test.velocity(0.0), (1.0, 0.0, 0.0))
    assert_velocity_close(test.velocity(2.0), (0.0, 1.0, 0.0))
    assert_velocity_close(test.velocity(4.0), (-1.0, 0.0, 0.0))
    assert_velocity_close(test.velocity(6.0), (0.0, -1.0, 0.0))


def test_square_facing_drives_then_turns():
    test = SquareMotionTest(speed=1.0, orientation="facing", size=2.0, turn_speed=2.0)
    # edge_time = 2 s; turn_time = (pi/2)/2 = pi/4 s.
    assert_velocity_close(test.velocity(0.0), (1.0, 0.0, 0.0))  # driving
    assert_velocity_close(
        test.velocity(2.0 + 0.01), (0.0, 0.0, 2.0)  # turning at the first corner
    )


def test_clamp_speed_bounds():
    assert clamp_speed(-1.0) == 0.0
    assert clamp_speed(1.0) == 1.0
    assert clamp_speed(1e6) == ROBOT_MAX_SPEED_M_PER_S


def test_parser_resolves_circle_params():
    args = build_motion_parser().parse_known_args(
        ["--shape", "circle", "--radius", "2.0", "--speed", "0.5", "--duration", "10"]
    )[0]
    test, duration, robot_id = resolve_motion_test(args)
    assert isinstance(test, CircleMotionTest)
    assert test.radius == 2.0
    assert test.speed == 0.5
    assert duration == 10.0
    assert robot_id == 0


def test_parser_resolves_square_params():
    args = build_motion_parser().parse_known_args(
        ["--shape", "square", "--size", "3.0", "--turn-speed", "1.5"]
    )[0]
    test, _, _ = resolve_motion_test(args)
    assert isinstance(test, SquareMotionTest)
    assert test.size == 3.0
    assert test.turn_speed == 1.5


def test_parser_clamps_speed():
    args = build_motion_parser().parse_known_args(
        ["--shape", "circle", "--speed", "999.0"]
    )[0]
    test, _, _ = resolve_motion_test(args)
    assert test.speed == ROBOT_MAX_SPEED_M_PER_S


def test_parser_rejects_negative_radius():
    args = build_motion_parser().parse_known_args(
        ["--shape", "circle", "--radius", "-1.0"]
    )[0]
    with pytest.raises(ValueError):
        resolve_motion_test(args)


def test_parser_requires_shape():
    with pytest.raises(SystemExit):
        build_motion_parser().parse_known_args(["--radius", "1.0"])


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-v"]))
