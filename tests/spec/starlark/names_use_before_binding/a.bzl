# Name binding: the later assignment makes y local throughout f.
y = "global"

def f():
    z = y  # ERROR local referenced before assignment
    y = "local"
    return z
