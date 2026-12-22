"""Open-loop robot motion tests.

Each motion test drives a robot along a predetermined trajectory and is defined
as its own self-contained unit: a :class:`~software.gameplay_tests.motion.motion_test.MotionTest`
subclass that declares its own configurable parameters. See the ``registry``
module for the set of available tests.
"""
