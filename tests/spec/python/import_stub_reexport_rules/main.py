# distributing.rst import conventions: in a stub only redundant aliases and __all__ re-export
from lib import Kept, Listed
from lib import os  # ERROR plain import in stub is private

Kept.bit_length
Listed.upper
