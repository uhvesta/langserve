class A:
    def f(self) -> None:
        def g() -> None:
            nonlocal __class__
            __class__ = A

        g()
