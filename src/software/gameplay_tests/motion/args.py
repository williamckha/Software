"""Command-line argument parsing for motion tests."""

import argparse
import sys

from software.gameplay_tests.motion.motion_test import (
    DURATION_PARAM,
    MotionTest,
    TestParam,
)
from software.gameplay_tests.motion.registry import MOTION_TESTS

ROBOT_ID_PARAM = TestParam(
    name="robot_id",
    type=int,
    default=0,
    help="ID of the robot to drive.",
)


def _add_param_argument(parser: argparse.ArgumentParser, param: TestParam) -> None:
    """Add a single TestParam as a command-line argument."""
    kwargs = {"type": param.type, "default": param.default}
    if param.choices is not None:
        kwargs["choices"] = param.choices
    parser.add_argument(f"--{param.name.replace('_', '-')}", **kwargs)


def build_motion_parser() -> argparse.ArgumentParser:
    """Build an argument parser for selecting a motion test and its params.

    Flags are generated from the registry of motion tests, so adding a new test
    automatically exposes its parameters on the command line.
    """
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(
        "--shape",
        choices=sorted(MOTION_TESTS.keys()),
        required=True,
        help="Trajectory shape to drive.",
    )

    # Union of all tests' parameters (deduplicated by name).
    seen = set()
    for test_class in MOTION_TESTS.values():
        for param in test_class.parameters():
            if param.name in seen:
                continue
            seen.add(param.name)
            _add_param_argument(parser, param)

    for param in (DURATION_PARAM, ROBOT_ID_PARAM):
        _add_param_argument(parser, param)

    return parser


def resolve_motion_test(args: argparse.Namespace) -> tuple[MotionTest, float, int]:
    """Build and validate the selected motion test from parsed arguments.

    :return: A tuple of (motion test, duration in seconds, robot id).
    """
    test_class = MOTION_TESTS[args.shape]

    params = {}
    for param in test_class.parameters():
        value = getattr(args, param.name)
        if param.normalize is not None:
            value = param.normalize(value)
        if param.validate is not None:
            error = param.validate(value)
            if error is not None:
                raise ValueError(f"--{param.name.replace('_', '-')} {error}")
        params[param.name] = value

    if DURATION_PARAM.validate is not None:
        error = DURATION_PARAM.validate(args.duration)
        if error is not None:
            raise ValueError(f"--duration {error}")

    test = test_class(**params)
    for warning in test.warnings():
        print(f"Warning: {warning}", file=sys.stderr)

    return test, args.duration, args.robot_id
