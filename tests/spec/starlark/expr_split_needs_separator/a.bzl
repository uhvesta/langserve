# string.split: no whitespace splitting.
def f():
    ok = "a b".split(" ", 1)
#   ^ type: list
    return "a b".split()  # ERROR sep is required
