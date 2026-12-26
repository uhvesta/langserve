# Functions: the default list lives as long as the function.
def collect(x, into = []):
    into.append(x)
    return into
