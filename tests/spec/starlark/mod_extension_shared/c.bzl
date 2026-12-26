# Extensions: compare the collected tags.
def check(names):
    n = names
#   ^ type: list
    if n != ["root:r", "user:u"]:
        fail(n)
