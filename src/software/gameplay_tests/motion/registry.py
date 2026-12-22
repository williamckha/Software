"""Registry of the available motion tests."""

from software.gameplay_tests.motion.circle_motion_test import CircleMotionTest
from software.gameplay_tests.motion.motion_test import MotionTest
from software.gameplay_tests.motion.square_motion_test import SquareMotionTest

#: Maps each test's command-line name to its implementation. Add a new test by
#: importing its class and including it in this tuple; the CLI discovers it
#: automatically.
MOTION_TESTS: dict[str, type[MotionTest]] = {
    cls.name: cls for cls in (CircleMotionTest, SquareMotionTest)
}
