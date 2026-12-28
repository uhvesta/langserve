# simple_stmts 7.11: star import without __all__ skips underscore names
from lib import *

public()
os.getcwd()
_private()  # ERROR! underscore names are not imported
