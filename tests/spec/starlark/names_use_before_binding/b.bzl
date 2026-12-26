# Name binding: the same shape is fine when the read is not executed.
y = "global"

def g(flag):
    if flag:
        print(y)
    y = "local"
    return y
