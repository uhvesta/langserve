"""What is caught may be of any class below the one that is named."""


class Failed(Exception):
    def __init__(self, code):
        self.code = code


def run():
    raise Failed(3)


try:
    run()
except Exception as e:
    print(e.code)  # ERROR~ `Exception` has none


def later():
    Failed(1).missing  # ERROR!
