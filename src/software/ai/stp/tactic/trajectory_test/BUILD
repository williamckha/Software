load("@gameplay_tests_deps//:requirements.bzl", "requirement")
load("@rules_cc//cc:cc_library.bzl", "cc_library")
load("@rules_python//python:defs.bzl", "py_test")

package(default_visibility = ["//visibility:public"])

cc_library(
    name = "trajectory_test_tactic",
    srcs = [
        "trajectory_test_tactic.cpp",
    ],
    hdrs = [
        "trajectory_test_fsm.h",
        "trajectory_test_tactic.h",
    ],
    deps = [
        "//software/ai/navigator/trajectory:test_trajectories",
        "//software/ai/stp/tactic",
        "//software/ai/stp/tactic:move_primitive",
    ],
)

py_test(
    name = "trajectory_test_field_test",
    srcs = [
        "trajectory_test_field_test.py",
    ],
    deps = [
        "//software:conftest",
        "//software/gameplay_tests/validation:validations",
        requirement("pytest"),
    ],
)
