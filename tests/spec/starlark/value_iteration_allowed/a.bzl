# Iteration: copies, views that materialize, and mutation after the loop.
def f():
    a = [1, 2]
    d = {"x": 1}
    for v in list(a):
        a.append(v)
    for v in a[:]:
        a.remove(v)
    for i, v in enumerate(d):
        d[v + str(i)] = i
    for k in d.keys():
        d.pop(k)
    for x, y in zip(a, a):
        a.append(x + y)
    for v in reversed(a):
        a.append(v)
    for v in a:
        break
    a.append(0)
    for i in range(len(a)):
        a[i] = a[i] + 1
    return a
