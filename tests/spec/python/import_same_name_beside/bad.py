import pkg.missing  # ERROR!
from pkg.gone import B  # ERROR!
from pkg.a import C  # ERROR!

print(B, C)
