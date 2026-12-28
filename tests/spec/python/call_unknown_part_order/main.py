# What is unknown in part says nothing, whichever function is looked at first.
import json


def outer(node):
    return plain(node)


def outer2(node):
    return loaded(node)


def outer3(node):
    return sized(node, 1)


def plain(node):
    if node:
        return "end"
    return node.value


def loaded(node):
    if node:
        return "end"
    return json.loads(node)


def sized(node, n: int):
    if n:
        return "end"
    return node.value


def use(node):
    plain(node).more
    loaded(node).more
    sized(node, 1).more
