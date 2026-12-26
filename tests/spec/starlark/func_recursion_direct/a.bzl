# Functions: a function calling itself.
def countdown(n):
    if n > 0:
        countdown(n - 1)  # ERROR recursion
