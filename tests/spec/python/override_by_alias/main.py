# a method that another name in the base stands for is not compared with it
class A:
    def f(self, a: int) -> int:
        return a
    g = f
class B(A):
    def g(self) -> int:
        return 1
