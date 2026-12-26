import os

def f(xs: list[str], n: list[int]):
    ds = set(map(os.path.abspath, filter(os.path.isdir, xs)))
    ds
#   ^ type: set[str]
    map(os.path.abspath, n)  # ERROR

def g(base: str):
    import glob
    ls = filter(os.path.isdir, glob.glob("%s/*" % base))
    ls
#   ^ type: filter[str]
    list(map(os.path.basename, ls))
