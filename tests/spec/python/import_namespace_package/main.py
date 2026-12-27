# import.rst 5.2.2 namespace packages: a directory without __init__ is importable
import ns.part
from ns.part import VALUE

ns.part.VALUE.bit_length()
VALUE.upper()  # ERROR! int has no upper
