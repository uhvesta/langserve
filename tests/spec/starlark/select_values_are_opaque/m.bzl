# select: the loading-phase value.
def wrap(name, srcs):
    t = type(srcs)
#   ^ type: string
    v = srcs
#   ^ type: select
    more = srcs + ["a.txt"] if False else srcs
    native.filegroup(name = name, srcs = more)
    r = native.existing_rule(name)["srcs"]
#   ^ type: tuple
