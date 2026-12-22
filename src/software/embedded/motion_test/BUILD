load("@robot_diagnostics_cli_deps//:requirements.bzl", "requirement")
load("@rules_pkg//:pkg.bzl", "pkg_tar")
load("@rules_python//python:defs.bzl", "py_binary")
load("//starlark:defs.bzl", "pkg_executable")

package(default_visibility = ["//visibility:public"])

py_binary(
    name = "motion_test",
    srcs = [
        ":cli.py",
    ],
    main = "cli.py",
    data = [
        "//proto:import_all_protos",
        "//software:py_constants.so",
        "//software:python_bindings.so",
        "//software/embedded/constants:py_constants",
    ],
    deps = [
        "//software/embedded/robot_diagnostics_cli:embedded_communication",
        "//software/embedded/robot_diagnostics_cli:embedded_data",
        "//software/gameplay_tests/motion:motion_tests",
        "@protobuf//:protobuf_python",
        requirement("rich"),
    ],
)

pkg_tar(
    name = "motion_test_tar",
    srcs = [
        ":motion_test_pkg",
    ],
    extension = "tar.gz",
)

pkg_executable(
    name = "motion_test_pkg",
    bin = ":motion_test",
    path = "motion_test",
)
