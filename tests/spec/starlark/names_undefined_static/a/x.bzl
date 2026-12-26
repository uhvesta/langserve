# Name resolution: static error.
def f():
    if False:
        nothing_here()  # ERROR undefined
