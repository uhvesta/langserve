# Label values: Label() is relative to this file, package_relative_label to the caller.
def show():
    a = Label(":t")
#   ^ type: Label
    p = a.package
#   ^ type: string
    n = a.name
#   ^ type: string
    r = a.repo_name
#   ^ type: string
    b = a.relative(":u") if False else None
    c = a.same_package_label("v")
#   ^ type: Label
    d = native.package_relative_label(":t")
    if p != "lib" or d.package != "" or str(a) != "@@//lib:t" or a == d:
        fail(a, d)
    e = Label(a)
#   ^ type: Label
    g = {a: 1, d: 2}
    h = str(a) + "x"
#   ^ type: string
    return g
