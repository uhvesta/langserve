"""What an inner function assigns on `self` is worked out with the names of that function."""


class Tuner:
    def __init__(self, names):
        self.names = names
        if names is None:
            print(self.copies)

        def hook(kwargs):
            self.copies = {name: kwargs[name] for name in self.names}
        self.hook = hook

    def use(self):
        self.hook({"a": 1})
        return self.copies


print(Tuner(["a"]).use())


class Outer:
    """The function inside has a `self` of its own."""

    def make(self):
        class Inner:
            def __init__(self):
                self.a = 1
        return Inner()


print(Outer().make().a)


def later():
    Outer().a  # ERROR!
    return kwargs  # ERROR!
