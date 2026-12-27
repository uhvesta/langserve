# executionmodel 4.2 resolution of names: a binding anywhere in a block makes the name local
total = 0


def read_only() -> int:
    return total + 1


def augmented() -> None:
    total += 1  # ERROR! local read before assignment


def declared() -> None:
    global total
    total += 1
    total.upper()  # ERROR int has no upper


def shadow() -> str:
    total = "local"
    return total.upper()


read_only().bit_length()
total.bit_length()
