# PEP 758: unparenthesized exception tuple cannot contain starred expressions
ES = (ValueError,)
try:
    pass
except ValueError, *ES:  # ERROR! unparenthesized exception tuple cannot contain starred expressions
    pass
