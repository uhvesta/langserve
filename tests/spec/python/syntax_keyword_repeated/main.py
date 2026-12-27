# expressions 6.3.4 calls: a keyword may not be repeated
def f(**kw): pass


f(a=1, a=2)  # ERROR! keyword repeated
