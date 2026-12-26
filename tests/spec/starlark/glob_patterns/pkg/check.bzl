# Glob: compares the result.
def check(name, got, want):
    t = type(got)
    if t != "list" or got != want:
        fail(name, got)
