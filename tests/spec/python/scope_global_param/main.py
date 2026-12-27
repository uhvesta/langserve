# simple_stmts 7.12 global: a parameter cannot be declared global
value = 1


def f(value: int) -> None:
    global value  # ERROR! name is parameter and global
