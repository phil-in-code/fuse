import sys

from setuptools import find_packages, setup


def is_platform_windows() -> bool:
    return sys.platform in ("win32", "cygwin")


def is_platform_mac() -> bool:
    return sys.platform == "darwin"


setup_options = {
    "packages": find_packages(exclude=["tests*", "tools*"]),
}

setup(**setup_options)
