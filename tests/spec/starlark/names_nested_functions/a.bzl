# Functions: a closure reads a variable assigned after its definition.
def outer():
    seen = []

    def inner():
        seen.append(later)

    later = "s"
    inner()
    later = 2
    inner()
    a = seen[0]
#   ^ type: string
    b = seen[1]
#   ^ type: int

    def level1():
        def level2():
            return later + 1

        return level2

    c = level1()()
#   ^ type: int
    k = lambda x, y = later: x + y
    d = k(1)
#   ^ type: int
    return a, b, c, d
