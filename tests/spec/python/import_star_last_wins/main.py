# simple_stmts 7.11: of two star imports, the later binding of a name wins
from first import *
from second import *

helper().upper()
helper().bit_length()  # ERROR str has no bit_length
only_first()
