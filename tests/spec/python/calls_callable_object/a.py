# narrowing: callable(x) on object narrows to a callable returning object
def f(obj: object) -> None:
    if callable(obj):
        a = obj
#       ^ type: variable a: (...) -> object
