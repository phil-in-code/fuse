import sys
from setuptools import setup, find_packages


def is_platform_windows() -> bool:
    return sys.platform in ('win32', 'cygwin')


def is_platform_mac() -> bool:
    return sys.platform == 'darwin'


setup_options = dict(
    packages=find_packages(exclude=['tests*']),
)

setup(**setup_options)
