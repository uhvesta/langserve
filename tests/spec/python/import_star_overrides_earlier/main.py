# simple_stmts 7.11: a star import rebinds names bound earlier
def helper() -> int:
    return 1


from lib import *

helper().upper()
helper().bit_length()  # ERROR str has no bit_length
