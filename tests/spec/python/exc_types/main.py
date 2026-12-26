# compound_stmts 8.4 except clause: the bound name has the clause's exception types
class MyError(Exception):
    code = 1


try:
    pass
except MyError as e:
    e.code.bit_length()
except (KeyError, ValueError) as e2:
    e2.args
    e2.code  # ERROR no attribute on these exceptions
except int:  # ERROR int is not an exception class
    pass
raise MyError() from None
