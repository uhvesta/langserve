import platform
import sys


def version() -> str:
    if platform.python_implementation() == "PyPy":
        return "%s.%s" % (sys.pypy_version_info.major, sys.pypy_version_info.minor)
    return platform.python_version()
