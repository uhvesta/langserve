# Special methods are looked up on the class, never by `__getattr__`. `Fake` has no `__call__`, and
# what its `__getattr__` gives is made of more of itself: asking that for `__call__` had no end.
import inspect
import threading


class Fake:
    lock = threading.Lock()

    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

    def reset(self, seen=None, *, value: bool = False, effect: bool = False):
        ret = self.value

    def __getattr__(self, name):
        with Fake.lock:
            found = self.__dict__['kids'].get(name)
            if found is None:
                found = self.child(parent=self, name=name, of=self, by=self)
            elif isinstance(found, Spec):
                try:
                    found = build(found.spec, found.flag, found.one, found.owner, found.name)
                except ValueError:
                    pass
                self.__dict__['kids'][name] = found
        return found


class Spec:
    def __init__(self, spec, flag=False, one=False, owner=None, name=None):
        self.spec = spec
        self.flag = flag
        self.one = one
        self.owner = owner
        self.name = name

    def __call__(self, **kwargs):
        return self


class More(Fake):
    pass


def build(spec, flag=False, one=False, parent=None, name=None, *, unsafe=False, **kwargs):
    Class = Fake
    if inspect.isdatadescriptor(spec):
        pass
    elif one and not callable(spec):
        Class = More
    made = Class(parent=parent, of=parent, new=name, name=name, **kwargs)
    return made


class Typed:
    def __getattr__(self, name: str) -> int:
        return len(name)


nn = Typed().size
#^ type: int
