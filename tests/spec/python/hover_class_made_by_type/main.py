# `type(name, bases, body)` makes a class
def f() -> None:
    a = type("Made", (Exception,), {})
    print(a)
         #^ type: type[Made]
