# import.rst 5.4.2: an explicit from-import in __init__ can replace the submodule attribute
from pkg import thing

thing().upper()
thing().bit_length()  # ERROR str has no bit_length
