class A:
    on = True
class B(A): ...
class C: ...
class S:
    def __init__(self, k: type[A] | type[C]):
        if k:
            if issubclass(k, A):
                self.al: A | None = k()
            else:
                self.al = B()
            self.al.on
            self.al.off  # ERROR
        else:
            self.al = None
