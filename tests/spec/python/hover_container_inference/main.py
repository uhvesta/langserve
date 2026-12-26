# annotations: inferred element types of displays and comprehensions
def f() -> None:
    xs = [1, 2]
    print(xs)
         #^ type: list[int]
    d = {"a": 1}
    print(d)
         #^ type: dict[str, int]
    s = {c for c in "abc"}
    print(s)
    ys = [str(i) for i in range(3)]
    print(ys)
         #^ type: list[str]
    t = (1, "a")
    print(t[1])
    z = t[1]
    print(z)
    n = len(xs)
    print(n)
         #^ type: int
