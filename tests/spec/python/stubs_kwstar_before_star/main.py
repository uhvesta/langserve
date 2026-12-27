# call syntax: iterable argument unpacking cannot follow keyword argument unpacking
def f(*args: object, **kwargs: object) -> None:
    pass
f(**{}, *[])  # ERROR! iterable argument unpacking cannot follow keyword argument unpacking
