# import.rst 5.4.2: importing a submodule binds it as an attribute of its package
import pkg.sub

pkg.sub.value.bit_length()
pkg.marker.upper()
pkg.sub.value.upper()  # ERROR! int has no upper
