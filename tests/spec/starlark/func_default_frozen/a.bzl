# Functions: the default list lives as long as the function.
def collect(x, into = []):
    into.append(x)  # ERROR cannot append to frozen default
    return into
