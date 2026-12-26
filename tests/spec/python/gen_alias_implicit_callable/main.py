# aliases implicit aliases: a plain alias of a class stays constructible
class Widget:
    size = 1


Alias = Widget
Ints = list[int]

Alias().size.bit_length()
Ints([1]).append(2)
w: Alias = Widget()
Ints().append("a")  # ERROR str into list of int
