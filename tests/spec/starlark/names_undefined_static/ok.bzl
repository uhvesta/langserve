# Name resolution: a later global is in scope for an earlier function body.
def f(flag):
    if flag:
        return later() + LATE
    return 0

def later():
    return 1

LATE = 2
