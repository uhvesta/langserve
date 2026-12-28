"""A `__new__` that takes anything hides the one of the base; an `__init__` still says what it takes."""
import datetime


class Nano(datetime.datetime):
    def __new__(cls, *args, **kw):
        nanos = kw.pop("nanosecond", 0)
        kw["microsecond"] = nanos // 1000
        return datetime.datetime.__new__(cls, *args, **kw)


print(Nano(2016, 12, 20, nanosecond=5000))


class Named:
    def __new__(cls, *args, **kw):
        return super().__new__(cls)

    def __init__(self, name):
        self.name = name


print(Named("a").name)


def later():
    Named(nome="a")  # ERROR!
