# Function calls: only one *args.
def g(*a):
    pass

def f():
    g(*[1], *[2])  # ERROR two star arguments
