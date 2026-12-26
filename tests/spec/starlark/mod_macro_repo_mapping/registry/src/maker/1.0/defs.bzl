# Labels in a macro resolve in the module that writes them.
def mine(name):
    a = Label("@c//:common")
#   ^ type: Label
    native.filegroup(name = name, srcs = [a])

def theirs(name):
    native.filegroup(name = name, srcs = ["@c//:common"])
