# executionmodel 4.2: a name not yet bound in a class body is looked up globally
size = 4


class Box:
    before = size + 1
    size = "big"
    after = size.upper()


Box.before + 1
Box.after.lower()
Box.size.bit_length()  # ERROR! str has no bit_length
size.bit_length()
