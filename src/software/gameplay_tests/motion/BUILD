load("@gameplay_tests_deps//:requirements.bzl", gameplay_requirement = "requirement")
load("@thunderscope_deps//:requirements.bzl", thunderscope_requirement = "requirement")
load("@rules_python//python:defs.bzl", "py_library", "py_test")

package(default_visibility = ["//visibility:public"])

py_library(
    name = "motion_tests",
    srcs = [
        "__init__.py",
        "args.py",
        "circle_motion_test.py",
        "motion_test.py",
        "registry.py",
        "square_motion_test.py",
    ],
    data = [
        "//software:python_bindings.so",
    ],
    deps = [
        "//software/embedded/constants:py_constants",
    ],
)

py_test(
    name = "motion_tests_test",
    srcs = ["motion_tests_test.py"],
    data = [
        "//software:python_bindings.so",
    ],
    deps = [
        ":motion_tests",
        "//software/embedded/constants:py_constants",
        gameplay_requirement("pytest"),
    ],
)

py_library(
    name = "motion_test_runner",
    srcs = [
        "conftest.py",
        "motion_test_runner.py",
    ],
    data = [
        "//software:py_constants.so",
        "//software:python_bindings.so",
    ],
    deps = [
        ":motion_tests",
        "//proto:import_all_protos",
        "//software/gameplay_tests:util",
        "//software/thunderscope:constants",
        "//software/thunderscope:estop_helpers",
        "//software/thunderscope:proto_unix_io",
        "//software/thunderscope:robot_communication",
        "//software/thunderscope:thread_safe_buffer",
        "//software/thunderscope:wifi_communication_manager",
        "//software/thunderscope:qt_dependency_bootstrap",
        gameplay_requirement("pytest"),
        thunderscope_requirement("pyqt6"),
        thunderscope_requirement("PyQt6-Qt6"),
    ],
)

py_test(
    name = "motion_field_test",
    srcs = ["motion_field_test.py"],
    data = [
        "//software:py_constants.so",
        "//software:python_bindings.so",
    ],
    deps = [
        ":motion_test_runner",
        "//software/gameplay_tests:util",
        gameplay_requirement("pytest"),
    ],
)
