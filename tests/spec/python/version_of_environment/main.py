# the Python version of the project's environment decides which branches there are
import sys


def run() -> None:
    if sys.version_info >= (3, 14):
        task = 1
    elif sys.version_info >= (3, 11):
        task = "a"
    else:
        task = b"a"
    task
#   ^ type: Literal['a']
#   ^ def: 9
