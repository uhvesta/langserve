# Name binding: a method call and element assignment do not bind the global.
items = []

def _fill():
    items.append(1)
    items[0] += 1
    return len(items)

COUNT = _fill()

def extend():
    return items
