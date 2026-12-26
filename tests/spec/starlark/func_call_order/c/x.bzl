# Function calls: ** is last.
def g(**k):
    pass

def f():
    g(**{}, a = 1)  # ERROR keyword after kwargs
