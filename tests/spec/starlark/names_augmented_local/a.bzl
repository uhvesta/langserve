# Name binding: there is no global statement.
count = 0

def bump():
    count += 1  # ERROR referenced before assignment
    return count
