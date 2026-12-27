# simple_stmts 7.12 global: the statement must precede all uses in the block
count = 1


def late() -> None:
    print(count)
    global count  # ERROR! name used before global declaration
