# Going through what may be None: the elements are those of what is not None, and None is a fault of its own.
from importlib.metadata import files, requires


def show() -> None:
    for path in files("x"):  # ERROR may be None
        print(path)
#             ^ type: path: PackagePath
    top = next(p for p in files("x") if p.name == "top")  # ERROR may be None
#              ^ type: p: PackagePath
    print(top)
#         ^ type: top: PackagePath


def deps(d: "list[str] | None", e: None) -> None:
    print([x for x in d])  # ERROR may be None
#          ^ type: x: str
    if d is not None:
        for y in d:
            print(y)
#                 ^ type: y: str
    for z in e:  # ERROR None cannot be gone through
        print(z)
    for s in requires("x") or []:
        print(s)
#             ^ type: s: str


def number(n: "list[str] | int") -> None:
    for i in n:  # ERROR an int cannot be gone through
        print(i)
