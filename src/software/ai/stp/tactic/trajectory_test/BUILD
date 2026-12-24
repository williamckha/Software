load("@rules_cc//cc:cc_library.bzl", "cc_library")

package(default_visibility = ["//visibility:public"])

cc_library(
    name = "trajectory_test_tactic",
    srcs = [
        "trajectory_test_fsm.cpp",
        "trajectory_test_tactic.cpp",
    ],
    hdrs = [
        "trajectory_test_fsm.h",
        "trajectory_test_tactic.h",
    ],
    deps = [
        "//proto/message_translation:tbots_protobuf",
        "//software/ai/navigator/trajectory:test_trajectories",
        "//software/ai/stp/tactic",
        "//software/ai/stp/tactic:move_primitive",
    ],
)
