# executionmodel 4.2.3: type parameters cannot be rebound with nonlocal
def outer[T]() -> None:
    def inner() -> None:
        nonlocal T  # ERROR! nonlocal binding not allowed for type parameter
