# Augmented assignments: immutable values.
T = (1,)
S = "s"

def f():
    t = T
    t += (2,)
    s = S
    s += "t"
    return t, s
