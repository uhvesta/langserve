# simple_stmts 7.11: an import binds in the scope where it appears
def f() -> str:
    import helper
    from helper import name

    return helper.name + name


def g() -> str:
    return helper.name  # ERROR helper not defined here
