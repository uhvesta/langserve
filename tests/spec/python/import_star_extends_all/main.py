# distributing.rst library interface: __all__ may be built from a submodule __all__
from agg import *

one()
two()
three()  # ERROR! not in __all__
