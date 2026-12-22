"""Command-line interface for running open-loop robot motion tests.

This runs on the robot and streams DirectVelocityControl primitives to
Thunderloop, the same way robot diagnostics drives the robot with a controller.
The available tests and their parameters are defined in the
``software.gameplay_tests.motion`` package.
"""

import argparse
import sys
import time

import proto.import_all_protos as protos
from software.embedded.robot_diagnostics_cli.embedded_communication import (
    EmbeddedCommunication,
)
from software.gameplay_tests.motion.motion_test import DURATION_PARAM, TestParam
from software.gameplay_tests.motion.registry import MOTION_TESTS

# How frequently primitives are sent to the robot, matching robot diagnostics.
SEND_INTERVAL_S = 0.01


def make_direct_velocity_primitive(
    vx: float, vy: float, angular_velocity: float
) -> protos.Primitive:
    """Build a Primitive that commands the given local-frame velocities.

    :param vx: forward velocity (m/s)
    :param vy: leftward velocity (m/s)
    :param angular_velocity: angular velocity (rad/s, positive = CCW)
    """
    motor_control = protos.MotorControl()
    motor_control.direct_velocity_control.velocity.x_component_meters = vx
    motor_control.direct_velocity_control.velocity.y_component_meters = vy
    motor_control.direct_velocity_control.angular_velocity.radians_per_second = (
        angular_velocity
    )
    direct_control = protos.DirectControlPrimitive(
        motor_control=motor_control, power_control=protos.PowerControl()
    )
    return protos.Primitive(direct_control=direct_control)


def resolve_params(
    parameters: list[TestParam], args: argparse.Namespace
) -> tuple[dict[str, object], str | None]:
    """Normalize and validate the given parameters against parsed args.

    :return: A tuple of (resolved parameter values, error message or None).
    """
    values: dict[str, object] = {}
    for param in parameters:
        value = getattr(args, param.name)
        if param.normalize is not None:
            value = param.normalize(value)
        if param.validate is not None:
            error = param.validate(value)
            if error is not None:
                return {}, f"--{param.name.replace('_', '-')} {error}"
        values[param.name] = value
    return values, None


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser, with one subcommand per registered test."""
    parser = argparse.ArgumentParser(
        description="Drive the robot in a predetermined open-loop trajectory.",
    )
    subparsers = parser.add_subparsers(dest="test_name", required=True, metavar="test")

    for name, test_class in MOTION_TESTS.items():
        subparser = subparsers.add_parser(name, help=test_class.help)
        for param in test_class.parameters() + [DURATION_PARAM]:
            kwargs = {"type": param.type, "default": param.default, "help": param.help}
            if param.choices is not None:
                kwargs["choices"] = param.choices
            subparser.add_argument(f"--{param.name.replace('_', '-')}", **kwargs)
        subparser.set_defaults(test_class=test_class)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    test_class = args.test_class
    test_params, error = resolve_params(test_class.parameters(), args)
    if error is not None:
        print(f"Error: {error}.", file=sys.stderr)
        return 1

    duration = args.duration
    if DURATION_PARAM.validate is not None:
        error = DURATION_PARAM.validate(duration)
        if error is not None:
            print(f"Error: --duration {error}.", file=sys.stderr)
            return 1

    test = test_class(**test_params)

    for warning in test.warnings():
        print(f"Warning: {warning}", file=sys.stderr)

    print(f"{test.describe()} for {duration:.2f} s. Press Ctrl-C to stop.")

    with EmbeddedCommunication() as embedded_communication:
        if not embedded_communication.setup_estop():
            print(
                "Error: no estop plugged in. This command controls the robot's "
                "motors and requires a physical estop.",
                file=sys.stderr,
            )
            return 1

        start_time = time.monotonic()
        try:
            while True:
                t = time.monotonic() - start_time
                if t >= duration:
                    break
                vx, vy, angular_velocity = test.velocity(t)
                embedded_communication.run_primitive(
                    make_direct_velocity_primitive(vx, vy, angular_velocity)
                )
                time.sleep(SEND_INTERVAL_S)
        except KeyboardInterrupt:
            pass
        finally:
            embedded_communication.send_primitive(
                protos.Primitive(stop=protos.StopPrimitive())
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
