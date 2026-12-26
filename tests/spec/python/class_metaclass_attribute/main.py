# datamodel 3.3.3 metaclasses: metaclass attributes are visible on the class, not the instance
class Meta(type):
    def registry(cls) -> list[str]:
        return []

    flag = 1


class Thing(metaclass=Meta):
    pass


class Sub(Thing):
    pass


Sub.registry().append("x")
Thing.flag.bit_length()
Thing().registry()  # ERROR metaclass method not on instance
