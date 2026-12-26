# the known side of `or` is shown, and what a test said about an unknown stays a hint
def f(un, flag: bool) -> None:
    a = un.x or 1
    print(a)
         #^ type: Literal[1]
    ok = isinstance(un, str) and un.lower() == "a"
    print(ok, un)
             #^ type: str
