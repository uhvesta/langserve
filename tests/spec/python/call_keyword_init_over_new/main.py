# With both `__new__` and `__init__`, a keyword goes to `__init__`'s parameter: that is the one read last.
class Call(tuple):
    def __new__(cls, value=(), name="", two=False):
        return tuple.__new__(cls, (name, value))

    def __init__(self, value=(), name=None, two=False):
        self.name = name


Call((), name="x", two=True)
#        ^ def: 6
#                  ^ def: 6


class OnlyNew:
    def __new__(cls, size: int = 0):
        return super().__new__(cls)


class Under(OnlyNew):
    pass


Under(size=1)
#     ^ def: 16


class Same:
    # `__init__` takes anything: the name says something only in `__new__`.
    def __new__(cls, depth: int = 0):
        return super().__new__(cls)

    def __init__(self, *args, **kwargs):
        pass


Same(depth=1)
#    ^ def: 30
