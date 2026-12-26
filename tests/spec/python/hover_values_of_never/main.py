# what comes of a value that cannot be cannot be either
class A:
    q = None
    def f(self) -> None:
        if self.q is not None:
            a = self.q
            b = a.go()
            print(b)
                 #^ type: Never
