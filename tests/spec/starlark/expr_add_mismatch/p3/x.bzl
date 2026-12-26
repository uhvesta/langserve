# Binary operators: + wants two numbers or two sequences of one kind.
def f():
    return (1,) + [1]  # ERROR dynamic type error
