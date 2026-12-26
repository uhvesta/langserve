# `int.__new__(cls)` makes one of `cls`
class Code(int):
    phrase: str
    def __new__(cls, value: int, phrase: str) -> "Code":
        me = int.__new__(cls, value)
        me.phrase = phrase
        return me
def f() -> None:
    a = Code(1, "")
    print(a)
         #^ type: Code
