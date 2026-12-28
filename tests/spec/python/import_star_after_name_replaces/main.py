"""A star import replaces what was imported under the same name above it."""
from lib import Client, Last, Other

print(Client().complete(), Client().send(), Last().b)


def later():
    Client().stop()  # ERROR!
    Other().a  # ERROR!
    Last().a  # ERROR!
