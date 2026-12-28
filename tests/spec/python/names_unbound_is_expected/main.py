"""A function that names the error expects it."""
import sys


def check_raises_name_error(f):
    try:
        f()
    except NameError as e:
        return str(e)
    raise AssertionError


def test_local():
    def f():
        print(x)  # ERROR~ on purpose
        x = 1
    try:
        f()
    except UnboundLocalError:
        pass


def test_helper():
    def f():
        del y  # ERROR~ on purpose
        y = 1
    check_raises_name_error(f)


def test_frame():
    def f():
        if 0:
            z = 0
        sys._getframe().f_locals["z"] = 3
        print(z)
    if sys.version_info >= (3, 13):
        f()


test_local()
test_helper()


def later():
    print(w)  # ERROR!
    w = 1
