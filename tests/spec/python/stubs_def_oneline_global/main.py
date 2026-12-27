# single-line def body handles global followed by semicolon
g = 0
def f() -> None: global g; g = 1
def h() -> int: return g
