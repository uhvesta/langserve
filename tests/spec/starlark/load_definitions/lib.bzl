# Name resolution: parameters, closures and comprehension variables.
LIMIT = 3

def helper(value):
    total = value + LIMIT
#                   ^ def: 2
    out = total
#         ^ type: int
    return out

def other():
    base = 10

    def inner(step):
        return base + step
#              ^ def: 12

    items = [inner(item) for item in range(2)]
    out = [items,
           helper(base)]
#          ^ def: 4
    return out
