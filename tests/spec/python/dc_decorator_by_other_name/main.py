import marks
from marks import s

@marks.s
class A:
    x: int
@s(order=True)
class B:
    x: int
@marks.attributes
class C:
    x: int
A(1)
B(1)
C(1)
A(1, 2)  # ERROR
