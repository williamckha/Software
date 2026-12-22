"""Re-export the motion test runner fixture for pytest discovery.

Mirrors ``software/conftest.py``, which re-exports the ``gameplay_test_runner``
fixture for field tests.
"""

from software.motion_tests.motion_test_runner import (  # noqa: F401
    motion_test_runner,
)
