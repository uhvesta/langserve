# import.rst 5.7 package relative imports with one and two dots
from top.inner import leaf

leaf.combined().upper()
leaf.combined().bit_length()  # ERROR str has no bit_length
