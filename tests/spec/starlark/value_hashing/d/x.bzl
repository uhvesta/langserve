# Hashing: membership of a list in a dict.
D = {"a": 1}

def f():
    return D.get([1])  # ERROR bad call
