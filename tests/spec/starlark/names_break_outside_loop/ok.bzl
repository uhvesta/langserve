# Break and continue: nested loops with conditions.
def f():
    for i in range(4):
        for j in range(4):
            if j > i:
                break
            if j:
                continue
        if i == 2:
            break
