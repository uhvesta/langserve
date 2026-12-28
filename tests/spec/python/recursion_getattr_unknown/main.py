# What `__getattr__` gives is partly unknown, also where working that out leads back to `__getattr__`.
def outside(*args): ...


class Fake:
    def __getattr__(self, name):
        found = self.kids.get(name)
        if found is None:
            found = outside
            self.kids[name] = found
        return found


def use(f: Fake) -> None:
    f.anything(1)
    f.kids["a"] = 1
    print(f.deep.deeper)


class Told:
    # What it gives is declared: that is all there is.
    def __getattr__(self, name: str) -> int:
        return 1


def told(t: Told) -> None:
    t.child.nothing  # ERROR an int has no such attribute
