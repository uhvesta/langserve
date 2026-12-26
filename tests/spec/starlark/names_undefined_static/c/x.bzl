# Name resolution: function blocks do not leak.
def f():
    secret = 1
    return secret

def g():
    return secret  # ERROR undefined
