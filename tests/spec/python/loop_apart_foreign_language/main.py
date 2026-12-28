"""What an unknown decorator does with the source of a function is not known."""
from surely_not_installed import kernel


@kernel
def work(n, state):
    for i, state in range(0, n):  # ERROR~ in Python itself an int
        state = (state, i)
    return state


def later():
    for a, b in range(3):  # ERROR!
        pass
