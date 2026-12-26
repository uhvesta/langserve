# Name resolution: parameter over global, comprehension over local, local over builtin.
x = "global"
y = [1]

def f(x):
    a = [x]
#        ^ type: int
    def g(y = x + 1):
        x = "inner"
        b = [x, y]
#            ^ type: string
        c = y
#       ^ type: int
        return b, c

    d = [[x] for x in ["comp"]]
    e = d[0][0]
#   ^ type: string
    h = x
#   ^ type: int
    len = "shadowed"
    i = [len]
#        ^ type: string
    return a, g(), e, h, i, y
