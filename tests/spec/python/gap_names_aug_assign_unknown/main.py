# gap (rich): augmented assignment on an attribute/local with an Unknown operand
class Style:
    def __iadd__(self, other: object) -> "Style":
        return self

def combine(s: Style, extra) -> Style:
    s += extra
    return s
