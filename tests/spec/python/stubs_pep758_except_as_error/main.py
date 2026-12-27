# PEP 758: multiple exception types must be parenthesized when using `as`
try:
    pass
except ValueError, TypeError as e:  # ERROR! multiple exception types must be parenthesized when using 'as'
    print(e)
