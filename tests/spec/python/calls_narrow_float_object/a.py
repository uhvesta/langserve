# narrowing: isinstance(obj, (bool, float, int, str)) on object keeps float and complex
def f(value: object) -> None:
    if isinstance(value, (bool, float, int, str)):
        a = value
#       ^ type: variable a: bool | float | int | str
    if isinstance(value, complex):
        b = value
#       ^ type: variable b: complex
