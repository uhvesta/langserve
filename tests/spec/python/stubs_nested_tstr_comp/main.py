# PEP 750: nested t-strings inside comprehensions do not leak inner field runs
def fmt(unknown: list[str]) -> object:
    return t'bad: {[t"{k!r}" for k in unknown]}'
