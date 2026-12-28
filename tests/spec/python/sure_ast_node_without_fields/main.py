"""Checkers want every field of a node; before 3.15 Python makes it and takes the rest later."""
import ast

node = ast.Expr()  # ERROR~ no value
node.value = ast.Constant(value=1)
print(ast.unparse(node))


def pair(a, b):
    return a, b


def later():
    pair(1)  # ERROR!
