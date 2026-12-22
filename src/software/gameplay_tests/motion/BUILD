load("@gameplay_tests_deps//:requirements.bzl", "requirement")
load("@rules_python//python:defs.bzl", "py_library", "py_test")

package(default_visibility = ["//visibility:public"])

py_library(
    name = "motion_tests",
    srcs = [
        "__init__.py",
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
        requirement("pytest"),
    ],
)
