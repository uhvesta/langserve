# PEP 696: dependent legacy TypeVar defaults on bare slice and slice[int]
def f(obj: object) -> None:
    if isinstance(obj, slice):
        s = obj
        print(s)
        #     ^ type: slice[Any, Any, Any]
        a = obj.start
        print(a)
        #     ^ type: Any
        b = obj.stop
        print(b)
        #     ^ type: Any
        c = obj.step
        print(c)
        #     ^ type: Any

def g(k: slice[int]) -> None:
    x = k
    print(x)
    #     ^ type: slice[int, int, int]
    y = k.step
    print(y)
    #     ^ type: int
