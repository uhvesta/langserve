import os

class S:
    n: int = 0
    def get(self) -> int: return self.n

def f(a: int) -> str:
    x: int = "x" # ERROR wrong type
    y = S().get() + "y" # ERROR bad operands
    f("s") # ERROR wrong argument
    f() # ERROR missing argument
    f(1, 2) # ERROR too many
    S().nope() # ERROR no such method
    os.nope # ERROR no such attribute
    f(1).nope() # ERROR str has none
    return 5 # ERROR wrong return
