# expressions 6.2.4 displays: the comprehension target does not leak or rebind
x = str("outer")
squares = [x * x for x in range(3)]
print(x.upper(), x)
     #^ type: str

pairs = {k: v for k, v in zip("ab", [1, 2])}
print(k)  # ERROR! undefined name
