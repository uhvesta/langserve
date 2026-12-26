# Special tokens: a dedent to a column that was never indented to.
def g(x):
    if x:
        return 1
  return 2  # ERROR indentation
