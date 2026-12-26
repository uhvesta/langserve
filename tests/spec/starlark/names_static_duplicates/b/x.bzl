# Function calls: duplicate keyword argument in unexecuted code.
def g(**kwargs):
    pass

def f():
    if False:
        g(x = 1, x = 2)  # ERROR duplicate keyword
