# an attribute has what the class gives it and what the methods do
class T: ...
class F:
    w = T
    def __init__(self) -> None:
        self.w = 1
def f(x: F) -> None:
    a = x.w
    print(a)
         #^ type: type[T] | int
