# datamodel 3.3.6 emulating callable objects: __call__ makes instances callable
class Adder:
    def __call__(self, a: int) -> int:
        return a + 1


class Silent:
    pass


Adder()(1).bit_length()
Adder()("a")  # ERROR str for int
Silent()()  # ERROR! not callable
n = 3
n()  # ERROR int not callable
