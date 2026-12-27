# expressions 6.12: no assignment expression in a comprehension iterable
out = [v for v in (w := range(3))]  # ERROR! walrus in iterable expression
