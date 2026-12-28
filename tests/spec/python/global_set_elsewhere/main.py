# A global that another function sets: here it may have either value, wherever that function stands.
FLAG = None
LATE = None


def before():
    late = LATE
    print(late)
#         ^ type: late: int | None


def check():
    global FLAG, LATE
    FLAG = False
    LATE = len("x")


def use():
    flag = FLAG
    print(flag)
#         ^ type: flag: bool | None
    if FLAG is None:
        return
    elif FLAG is False:
        only = FLAG
        print(only)
#             ^ type: only: Literal[False]


# Set once and nowhere else: always None.
NOTHING = None


def nothing():
    n = NOTHING
    print(n)
#         ^ type: n: None


def shadow():
    # Its own `FLAG`, no `global`.
    FLAG = "x"
    print(FLAG)
#         ^ type: FLAG: Literal['x']
