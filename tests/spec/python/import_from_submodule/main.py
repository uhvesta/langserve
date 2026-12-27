# import.rst 5.2 / simple_stmts 7.11: from package import submodule
from pkg import sub, marker
from pkg.sub import value as v

sub.value + v
marker.upper()
from pkg import missing  # ERROR! no such name or submodule
