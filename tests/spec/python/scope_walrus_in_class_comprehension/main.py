# expressions 6.12: assignment expression in a comprehension in a class body is invalid
class A:
    vals = [y := 1 for _ in range(2)]  # ERROR! walrus in class body comprehension
