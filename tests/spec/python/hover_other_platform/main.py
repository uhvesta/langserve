# a block for another platform is not run here, but what it assigns is known in it
import sys


def f(contents: list[str]):
    if sys.platform.startswith("atari"):
        count: int = 1
        for item in contents:
            name, dot, suffix = item.partition(".")
            print(item, name)
            #     ^ type: str
            #           ^ type: str
        size = len(contents)
        print(size, count)
        #     ^ type: int
        #           ^ type: int
    if sys.platform == "win32":
        with open("a") as h:
            line = h.readline()
            print(line)
            #     ^ type: str
