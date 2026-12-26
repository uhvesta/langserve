# simple_stmts 7.14 type statement: the value is evaluated lazily and may refer forward
type Tree = Leaf | list[Tree]


class Leaf:
    def __init__(self, v: int) -> None:
        self.v = v


ok: Tree = [Leaf(1), [Leaf(2), []]]
bad: Tree = [Leaf(1), 3]  # ERROR int is not a Tree
