from maker import field, model


@model
class P:
    x = field()
    y = field()


p = P(x=1, y=2)
print(p.x + p.y)
