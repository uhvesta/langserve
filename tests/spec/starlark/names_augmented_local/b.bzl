# Name binding: a method call mutates the global without binding it.
items = []

def extend():
    items.append(1)
    items[0] += 1
    return items
