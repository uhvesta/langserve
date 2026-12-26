# executionmodel 4.2: a comprehension in a class body sees only the first iterable from the class
class Table:
    width = 3
    ok = [i for i in range(width)]
    bad = [i + width for i in range(3)]  # ERROR! class name not visible in comprehension

    names = ("a", "b")
    upper = {n.upper() for n in names}
