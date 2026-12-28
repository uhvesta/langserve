"""Classes of one name, written again and again in one function: a base is the one before."""


def diamond():
    class A:
        pass

    class B(A):
        pass

    class C(A):
        pass

    class E(B, C):
        pass

    class A(type):
        pass

    class C(A, B):
        pass
    return E


def later():
    class C:
        pass

    class B(C):
        pass

    class D(C, B):  # ERROR!
        pass
    return D


def again():
    class C:
        pass

    class B:
        pass

    class C(B):
        pass

    class D(B, C):  # ERROR!
        pass
    return D


print(diamond())
