# leaf module using relative imports
from .. import BASE
from ..sibling import NUM
from . import peer
from .peer import WORD


def combined() -> str:
    return BASE * NUM + peer.WORD + WORD
