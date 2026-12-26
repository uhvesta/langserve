# expressions 6.3.4 calls: a positional argument may not follow a keyword argument
def f(a, b): pass


f(a=1, *[2])
f(a=1, 2)  # ERROR! positional after keyword
