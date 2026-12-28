"""Putting another module in place makes no names here."""
import sys
import types

sys.modules["made_up"] = types.ModuleType("made_up")


def later():
    return fail  # ERROR!
