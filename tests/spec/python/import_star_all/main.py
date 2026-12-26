# simple_stmts 7.11: star import honours __all__, even for underscore names
from lib import *

_listed().upper()
public()
unlisted()  # ERROR! not exported by __all__
