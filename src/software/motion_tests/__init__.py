"""Open-loop robot motion tests.

Each motion test drives a robot along a predetermined trajectory and is defined
as its own self-contained unit: a :class:`~software.motion_tests.motion_test.MotionTest`
subclass that declares its own configurable parameters. The tests are launched
from the main PC via :mod:`software.motion_tests.motion_test_runner`, which
streams DirectControlPrimitives to the robot.
"""
