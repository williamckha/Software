"""Field-test runner for driving a robot through an open-loop motion test.

Launched from the main PC (like other field tests), this sets up WiFi and robot
communication and streams DirectControlPrimitives to the robot over the network.
"""

import time

import proto.import_all_protos as protos
import pytest
from software.gameplay_tests.motion.motion_test import MotionTest
from software.gameplay_tests.util import load_command_line_arguments
from software.py_constants import getRobotMulticastChannel
from software.thunderscope.constants import EstopMode, IndividualRobotMode
from software.thunderscope.estop_helpers import get_estop_config
from software.thunderscope.proto_unix_io import ProtoUnixIO
from software.thunderscope.robot_communication import RobotCommunication
from software.thunderscope.wifi_communication_manager import WifiCommunicationManager

# How frequently DirectControlPrimitives are sent to the robot.
SEND_INTERVAL_S = 0.01


class MotionTestDriver:
    """Streams DirectControlPrimitives to a robot to drive a motion test."""

    def __init__(self, robot_communication: RobotCommunication, proto_unix_io: ProtoUnixIO):
        self.robot_communication = robot_communication
        self.proto_unix_io = proto_unix_io

    def drive(self, test: MotionTest, robot_id: int, duration: float) -> None:
        """Drive the robot along the given motion test for the given duration."""
        self._wait_for_estop_play()

        self.robot_communication.toggle_individual_robot_control_mode(
            robot_id, IndividualRobotMode.MANUAL
        )

        start_time = time.monotonic()
        try:
            while time.monotonic() - start_time < duration:
                t = time.monotonic() - start_time
                vx, vy, angular_velocity = test.velocity(t)

                motor_control = protos.MotorControl()
                motor_control.direct_velocity_control.velocity.x_component_meters = vx
                motor_control.direct_velocity_control.velocity.y_component_meters = vy
                motor_control.direct_velocity_control.angular_velocity.radians_per_second = (
                    angular_velocity
                )
                self.proto_unix_io.send_proto(protos.MotorControl, motor_control)
                time.sleep(SEND_INTERVAL_S)
        finally:
            # Stop the robot and relinquish control.
            self.proto_unix_io.send_proto(protos.MotorControl, protos.MotorControl())
            self.robot_communication.toggle_individual_robot_control_mode(
                robot_id, IndividualRobotMode.NONE
            )

    def _wait_for_estop_play(self) -> None:
        """Block until the estop is in the PLAY state."""
        while not self.robot_communication.estop_is_playing:
            time.sleep(0.1)


@pytest.fixture
def motion_test_runner():
    """Set up WiFi and robot communication from the main PC and yield a driver."""
    field_args = load_command_line_arguments(allow_unrecognized=True)

    if field_args.interface is None:
        raise ValueError("--interface is required to communicate with the robots")

    estop_mode, estop_path = get_estop_config(
        field_args.keyboard_estop, field_args.disable_communication
    )

    proto_unix_io = ProtoUnixIO()

    with (
        WifiCommunicationManager(
            current_proto_unix_io=proto_unix_io,
            multicast_channel=getRobotMulticastChannel(field_args.channel),
            should_setup_full_system=False,
            interface=field_args.interface,
        ) as wifi_communication_manager,
        RobotCommunication(
            current_proto_unix_io=proto_unix_io,
            communication_manager=wifi_communication_manager,
            estop_mode=estop_mode,
            estop_path=estop_path,
        ) as robot_communication,
    ):
        if estop_mode == EstopMode.KEYBOARD_ESTOP:
            robot_communication.toggle_keyboard_estop()

        yield MotionTestDriver(robot_communication, proto_unix_io)
