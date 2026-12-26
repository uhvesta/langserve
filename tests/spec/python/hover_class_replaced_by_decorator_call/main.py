# the statement of a class speaks for it where a call gives something unknown
from nowhere import deco
class A:
    def __init__(self, x: int) -> None:
        self.x = x
A = deco(A)
b = A(1)
c = b
print(c)
     #^ type: A
