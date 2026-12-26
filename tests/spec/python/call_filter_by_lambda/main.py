def f(xs: list[int], c):
    a = filter(lambda x: x in c, xs)
    a
   #^ type: filter[int]
    b = list(filter(lambda x: bool(x), xs))
    b
   #^ type: list[int]
