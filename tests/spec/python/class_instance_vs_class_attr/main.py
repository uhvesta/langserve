# datamodel 3.2 classes: instance attributes are not attributes of the class
class Counter:
    shared = 0

    def __init__(self) -> None:
        self.mine = "m"


Counter.shared.bit_length()
Counter().shared.bit_length()
Counter().mine.upper()
Counter.mine  # ERROR instance attribute accessed on class
