# Name binding: globals may be mutated before the module is frozen.
D = {}
D["a"] = 1
D["a"] += 1
L = [0, 0]
L[1] = 2
L[0] += 5

def _grow():
    L.append(3)
    D["b"] = 2
    return len(L)

N = _grow()
M = [N]; _n = N + 1
#    ^ type: int
