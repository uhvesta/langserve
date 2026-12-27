# simple_stmts 7.6 return: may only occur inside a function
class A:
    return 1  # ERROR! return outside function
