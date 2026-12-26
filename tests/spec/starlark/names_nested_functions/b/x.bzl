# Functions: the inner augmented assignment makes total local to inner.
def outer():
    total = 0

    def inner():
        total += 1  # ERROR referenced before assignment

    inner()
    return total
