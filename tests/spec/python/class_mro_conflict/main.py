# datamodel 3.3.3: no consistent method resolution order
class A:
    pass


class B(A):
    pass


class C(A, B):  # ERROR! cannot create consistent MRO
    pass
