# Predeclared block: redefining len and list at module level.
def len(x):
    return 10

def use(dict):
    list = dict + 1
    n = len("abc")
#   ^ type: int
    type_ = n + list
#           ^ def: 7
    return type_
