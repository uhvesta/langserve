# Function calls: order is checked statically.
def g(a, b):
    pass

def f():
    g(a = 1, 2)  # ERROR positional after keyword
