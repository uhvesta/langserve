# PEP 758: parenthesized starred exception tuple and bare except *ES are valid
ES = (ValueError,)
try:
    pass
except (ValueError, *ES):
    pass
try:
    pass
except *ES:
    pass
