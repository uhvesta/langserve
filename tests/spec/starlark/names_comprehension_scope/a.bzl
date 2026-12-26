# Comprehensions: the first iterable is resolved outside the comprehension.
def shadow(v):
    v2 = [v for v in range(v)]
    total = v + len(v2)
#   ^ type: int
    out = total
#         ^ def: 4
    xs = [[1, 2], [3]]
    flat = [x for x in xs for x in x]
    names = {v: str(v) for v in flat if v > 1}
    keys = [k for k in names]
    first = keys[0]
#   ^ type: int
    label = names[first]
#   ^ type: string
    pairs = [(a, b) for a, b in [(1, "x")] for a in [b]]
    head = pairs[0][0]
#   ^ type: string
    return total, label, head
