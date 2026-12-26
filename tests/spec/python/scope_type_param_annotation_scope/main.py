# executionmodel 4.2.3 annotation scopes: type parameters are visible in the class and its methods
class Stack[T]:
    def __init__(self) -> None:
        self.items: list[T] = []

    def push(self, item: T) -> None:
        self.items.append(item)

    def first(self) -> T:
        x: T = self.items[0]
        return x


def ident[U](u: U) -> U:
    copy: U = u
    return copy


s = Stack[int]()
s.push(1)
s.push("x")  # ERROR str not assignable to int
ident("a").upper()
print(U)  # ERROR! type parameter not visible at module level
