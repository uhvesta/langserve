# narrowing: a member access path is narrowed and reset by assignment
class Node:
    def __init__(self) -> None:
        self.next: Node | None = None
        self.val: int | None = None


def f(n: Node, other: Node) -> None:
    if n.next and n.next.val is not None:
        n.next.val.bit_length()
    n.next.val  # ERROR next may be None
    if n.val is not None:
        n.val.bit_length()
        n = other
        n.val.bit_length()  # ERROR narrowing lost on reassignment
