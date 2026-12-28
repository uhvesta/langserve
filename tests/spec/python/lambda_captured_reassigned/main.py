# A lambda sees every value its variable gets, also when one of them is not known.
def bounds(view, raises):
    m = view(b"abc")
    raises(IndexError, lambda: str(m))
#                                  ^ type: m: ? | None
    m = None


def both(raises):
    m = 1
    raises(IndexError, lambda: str(m))
#                                  ^ type: m: int | str
    m = "a"


def known(raises):
    m = [1]
    raises(IndexError, lambda: m[6])
#                              ^ type: m: list[int]


def narrowed(m: "list[int] | None", raises):
    # Never set again: what is known here is known in the lambda.
    if m is not None:
        raises(IndexError, lambda: m[6])
#                                  ^ type: m: list[int]
