# enums literal expansion: all members covered means the fallthrough is unreachable
from enum import Enum, auto
from typing import assert_never


class State(Enum):
    ON = auto()
    OFF = auto()
    BROKEN = auto()


def full(s: State) -> str:
    match s:
        case State.ON:
            return "on"
        case State.OFF | State.BROKEN:
            return "off"


def partial(s: State) -> str:
    match s:
        case State.ON:
            return "on"
        case State.OFF:
            return "off"
        case _:
            assert_never(s)  # ERROR BROKEN not handled


def chain(s: State) -> int:
    if s is State.ON:
        return 1
    elif s == State.OFF:
        return 2
    elif s is State.BROKEN:
        return 3
    else:
        assert_never(s)
