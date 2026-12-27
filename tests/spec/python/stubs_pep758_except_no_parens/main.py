# PEP 758: unparenthesized multiple exception types without `as`
try:
    pass
except ValueError, TypeError:
    pass
try:
    pass
except* ValueError, TypeError:
    pass
try:
    pass
except (ValueError, TypeError) as e:
    print(e)
try:
    pass
except (ValueError,) as e:
    print(e)
