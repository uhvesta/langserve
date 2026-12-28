# `Unknown | str` for a constrained type variable: the known part decides it.
import os


def names(path):
    p = path or "."
    with os.scandir(p) as found:
        for entry in found:
            print(entry)
#                 ^ type: entry: DirEntry[str]
            name = entry.name
            print(name)
#                 ^ type: name: str


def raw(path, known: bytes):
    p = path or known
    for entry in os.scandir(p):
        name = entry.name
        print(name)
#             ^ type: name: bytes


def nothing_known(path):
    for entry in os.scandir(path):
        name = entry.name
        print(name)
