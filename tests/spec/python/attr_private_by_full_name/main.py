class Handler:
    def __init__(self):
        self.__count = 0

    def __step(self):
        self.__count += 1


class _Under:
    def __init__(self):
        self.__a = 1


class Sub(Handler):
    pass


h = Handler()
h._Handler__step()  # ERROR~ checkers do not know the full name
print(h._Handler__count, _Under()._Under__a, Sub()._Handler__count)  # ERROR~ the same


def later():
    h._Handler__missing  # ERROR!
    Sub()._Sub__count  # ERROR!
