# Where all that is unknown is that the function calls itself, the other returns say what it gives.
def count(n: int):
    if n < 2:
        return n
    return count(n - 1)


def named(n: int):
    if n < 2:
        return n
    got = named(n - 1)
    return got


def fact(n: int):
    if n < 2:
        return n
    return n * fact(n - 1)


def summed(n: int):
    total = n
    if n > 2:
        total += summed(n - 1)
    return total


def either(n: int):
    return n if n < 2 else either(n - 1)


def even(n: int):
    if n == 0:
        return "even"
    return odd(n - 1)


def odd(n: int):
    if n == 0:
        return "odd"
    return even(n - 1)


class Tree:
    def __init__(self, up: "Tree | None", n: int) -> None:
        self.up = up
        self.n = n

    def depth(self):
        if self.up is None:
            return self.n
        return self.up.depth() + 1


async def later(n: int):
    if n < 2:
        return n
    return await later(n - 1)


def forever(n: int):
    return forever(n + 1)


async def use(t: Tree) -> None:
    count(3).nothing  # ERROR int has no such attribute
    named(3).nothing  # ERROR int has no such attribute
    fact(3).nothing  # ERROR int has no such attribute
    summed(3).nothing  # ERROR int has no such attribute
    either(3).nothing  # ERROR int has no such attribute
    even(3).nothing  # ERROR str has no such attribute
    odd(3).nothing  # ERROR str has no such attribute
    t.depth().nothing  # ERROR int has no such attribute
    (await later(3)).nothing  # ERROR int has no such attribute
    got = count(3)
    print(got)
#         ^ type: got: int
    count(3).bit_length()
    even(3).upper()


def last() -> None:
    forever(3).nothing
