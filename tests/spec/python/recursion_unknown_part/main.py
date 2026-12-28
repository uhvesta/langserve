# A function that calls itself, straight or through others, and gives something unknown besides:
# nothing can be said about what is asked of its result.
def walk(node, n: int):
    if n < 2:
        return n
    # An attribute of what the call gives is unknown of its own.
    return walk(node.next, n - 1).other


def first(node, n: int):
    if n < 2:
        return n
    found = first(node, n - 1)
    if found:
        return found
    return node.value


def ping(node, n: int):
    if n < 2:
        return n
    return pong(node, n - 1)


def pong(node, n: int):
    if n < 2:
        return "end"
    if n < 5:
        return node.value
    return ping(node, n - 1)


def left(node, n: int):
    if n < 2:
        return n
    return right(node, n - 1).other


def right(node, n: int):
    if n < 2:
        return "end"
    return left(node, n - 1)


class Tree:
    def __init__(self, kids):
        self.kids = kids

    def find(self, name):
        for k in self.kids:
            got = k.find(name)
            if got:
                return got
        if name:
            return self.find("").inner
        return self


def use(node, t: Tree) -> None:
    walk(node, 3).more
    first(node, 3).more
    ping(node, 3).more
    pong(node, 3).more
    left(node, 3).more
    right(node, 3).more
    t.find("a").more
