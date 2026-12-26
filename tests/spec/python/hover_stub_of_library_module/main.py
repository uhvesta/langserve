# modules of the standard library are read from their stubs, dynamic imports are not known
import threading, enum
def f() -> None:
    a = threading.Lock()
    print(a)
         #^ type: lock
    b = threading.local()
    print(b)
         #^ type: _local
    c = __import__("x")
    print(c.y)
    d = enum.Enum("D", "a b")
    print(d)
