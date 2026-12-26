# datamodel 3.3.7 iterators: __iter__ and __next__, and the __getitem__ sequence protocol
class Countdown:
    def __init__(self) -> None:
        self.n = 3

    def __iter__(self) -> "Countdown":
        return self

    def __next__(self) -> int:
        if not self.n:
            raise StopIteration
        self.n -= 1
        return self.n


class Old:
    def __getitem__(self, i: int) -> str:
        return "a"[i]


class Not:
    def __next__(self) -> int:
        return 1


for v in Countdown():
    v.bit_length()
for s in Old():
    s.upper()
x, y = Countdown()
x.bit_length()
for z in Not():  # ERROR no __iter__
    pass
list(Countdown())[0].upper()  # ERROR int has no upper
