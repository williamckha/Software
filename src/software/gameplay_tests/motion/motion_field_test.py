"""Field test that drives a robot along a predetermined open-loop trajectory.

Launched from the main PC (like other field tests) and streams
DirectControlPrimitives to the robot over WiFi.

Usage:
    bazel run //software/gameplay_tests/motion:motion_field_test -- \
        --run_field_test --interface <interface> --channel <channel> \
        --shape circle --radius 1.0 --speed 0.5 --duration 30
"""

from software.gameplay_tests.motion.args import build_motion_parser, resolve_motion_test


def test_motion(motion_test_runner):
    args = build_motion_parser().parse_known_args()[0]
    test, duration, robot_id = resolve_motion_test(args)
    motion_test_runner.drive(test, robot_id, duration)


if __name__ == "__main__":
    from software.gameplay_tests.util import pytest_main

    pytest_main(__file__)
