# One part of a union that the operator does not take does not hide what the others give.
def minus(a: "int | str") -> None:
    c = a - 1  # ERROR a str has no minus
    print(c)
#         ^ type: c: int | ?


def none(a: "bytes | str") -> None:
    c = a - 1  # ERROR neither has a minus
    print(c)
#         ^ type: c: ?


def fits(a: "int | float") -> None:
    c = a - 1
    print(c)
#         ^ type: c: int | float


class Reader:
    def __init__(self):
        self.length = "UNKNOWN"

    def begin(self, n):
        self.length = int(n)

    def read(self, s):
        self.length -= len(s)  # ERROR a str has no minus
        left = self.length
        print(left)
#             ^ type: left: int | ?
