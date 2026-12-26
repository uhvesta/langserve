# annotations string annotations: quoted unions and self references
from __future__ import annotations


class Tree:
    left: Tree | None = None

    def add(self, other: Tree) -> Forest:
        return Forest([self, other])


class Forest:
    def __init__(self, trees: list[Tree]) -> None:
        self.trees = trees


Tree().add(Tree()).trees[0].left
x: "int | None" = None
y: "list[Tree]" = [1]  # ERROR int is not Tree
