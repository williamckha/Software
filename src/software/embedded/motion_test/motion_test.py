"""Field test that drives a robot in a predetermined open-loop trajectory.

Sends DirectVelocityControl primitives to Thunderloop (the same way robot
diagnostics drives the robot with an xbox controller) to move the robot along a
circle or square. The robot is driven open-loop, so the actual path depends on
the robot's physical characteristics; use conservative speeds and clear space.
"""

import argparse
import math
import sys
import time

import proto.import_all_protos as protos
from software.embedded.constants.py_constants import (
    ROBOT_MAX_ANG_SPEED_RAD_PER_S,
    ROBOT_MAX_SPEED_M_PER_S,
)
from software.embedded.robot_diagnostics_cli.embedded_communication import (
    EmbeddedCommunication,
)

# How frequently primitives are sent to the robot, matching robot diagnostics.
SEND_INTERVAL_S = 0.01

DEFAULT_SPEED_M_PER_S = 0.5
DEFAULT_RADIUS_M = 1.0
DEFAULT_SQUARE_SIZE_M = 1.0
DEFAULT_DURATION_S = 30.0
DEFAULT_TURN_SPEED_RAD_PER_S = 2.0


def clamp(value: float, lower: float, upper: float) -> float:
    """Clamp value to the inclusive range [lower, upper]."""
    return max(lower, min(upper, value))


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


def circle_velocity(t: float, speed: float, radius: float, orientation: str):
    """Return (vx, vy, angular_velocity) to trace a circle of the given radius.

    :param t: elapsed time (s)
    :param speed: tangential speed (m/s)
    :param radius: circle radius (m)
    :param orientation: "facing" to rotate with the direction of travel, or
        "fixed" to keep the robot's orientation constant while strafing
    """
    angular_rate = speed / radius  # rad/s needed to trace the circle
    if orientation == "facing":
        # Drive forward while rotating so the robot always faces the direction
        # of travel (tangent to the circle).
        return speed, 0.0, angular_rate
    # Orientation is fixed: the local velocity vector rotates around the robot
    # so the robot strafes its way around the circle without turning.
    return speed * math.cos(angular_rate * t), speed * math.sin(angular_rate * t), 0.0


def square_velocity(
    t: float, size: float, speed: float, orientation: str, turn_speed: float
):
    """Return (vx, vy, angular_velocity) to trace a square of the given size.

    :param t: elapsed time (s)
    :param size: length of each edge (m)
    :param speed: edge traversal speed (m/s)
    :param orientation: "facing" to turn 90 deg at each corner, or "fixed" to
        keep orientation constant while strafing along each edge
    :param turn_speed: in-place turn speed (rad/s) used at corners when
        orientation is "facing"
    """
    edge_time = size / speed

    if orientation == "facing":
        turn_time = (math.pi / 2.0) / turn_speed
        segment_time = edge_time + turn_time
        phase = t % (4 * segment_time)
        segment = int(phase // segment_time)
        within_segment = phase - segment * segment_time
        if within_segment < edge_time:
            return speed, 0.0, 0.0  # driving an edge
        return 0.0, 0.0, turn_speed  # turning in place at a corner

    # Fixed orientation: strafe along each edge without rotating.
    phase = t % (4 * edge_time)
    edge = int(phase // edge_time)
    velocities = [(speed, 0.0), (0.0, speed), (-speed, 0.0), (0.0, -speed)]
    vx, vy = velocities[edge % 4]
    return vx, vy, 0.0


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description="Drive the robot in a predetermined open-loop trajectory.",
    )
    parser.add_argument(
        "shape",
        choices=["circle", "square"],
        help="Trajectory shape to drive.",
    )
    parser.add_argument(
        "--orientation",
        choices=["facing", "fixed"],
        default="facing",
        help=(
            "Whether the robot faces its direction of travel (facing, default) "
            "or keeps a fixed orientation while strafing (fixed)."
        ),
    )
    parser.add_argument(
        "--radius",
        type=float,
        default=DEFAULT_RADIUS_M,
        help=f"Radius of the circle in meters (default {DEFAULT_RADIUS_M}).",
    )
    parser.add_argument(
        "--size",
        type=float,
        default=DEFAULT_SQUARE_SIZE_M,
        help=f"Edge length of the square in meters (default {DEFAULT_SQUARE_SIZE_M}).",
    )
    parser.add_argument(
        "--speed",
        type=float,
        default=DEFAULT_SPEED_M_PER_S,
        help=(
            "Linear speed in m/s "
            f"(clamped to [0, {ROBOT_MAX_SPEED_M_PER_S}], default {DEFAULT_SPEED_M_PER_S})."
        ),
    )
    parser.add_argument(
        "--turn-speed",
        type=float,
        default=DEFAULT_TURN_SPEED_RAD_PER_S,
        help=(
            "In-place turn speed in rad/s used at square corners when facing "
            f"(default {DEFAULT_TURN_SPEED_RAD_PER_S})."
        ),
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=DEFAULT_DURATION_S,
        help=f"Total time to drive in seconds (default {DEFAULT_DURATION_S}).",
    )
    return parser.parse_args(argv)


def main(argv) -> int:
    args = parse_args(argv)

    speed = clamp(args.speed, 0.0, ROBOT_MAX_SPEED_M_PER_S)
    turn_speed = clamp(
        args.turn_speed, 0.0, ROBOT_MAX_ANG_SPEED_RAD_PER_S
    )

    if args.shape == "circle":
        if args.radius <= 0:
            print("Error: --radius must be positive.", file=sys.stderr)
            return 1
        if args.orientation == "facing":
            angular_rate = speed / args.radius
            if angular_rate > ROBOT_MAX_ANG_SPEED_RAD_PER_S:
                print(
                    f"Warning: circle of radius {args.radius} m at {speed} m/s "
                    f"requires {angular_rate:.2f} rad/s, above the robot max of "
                    f"{ROBOT_MAX_ANG_SPEED_RAD_PER_S:.2f} rad/s. The robot will "
                    "not trace the requested radius.",
                    file=sys.stderr,
                )
        compute_velocity = lambda t: circle_velocity(
            t, speed, args.radius, args.orientation
        )
    else:
        if args.size <= 0:
            print("Error: --size must be positive.", file=sys.stderr)
            return 1
        compute_velocity = lambda t: square_velocity(
            t, args.size, speed, args.orientation, turn_speed
        )

    print(
        f"Driving a {args.shape} ({args.orientation} orientation) at "
        f"{speed:.2f} m/s for {args.duration:.2f} s. Press Ctrl-C to stop."
    )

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
                if t >= args.duration:
                    break
                vx, vy, angular_velocity = compute_velocity(t)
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
    sys.exit(main(sys.argv[1:]))
