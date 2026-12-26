# Legacy macros: native.* in place of the BUILD globals.
def pair(name, visibility = None, **kwargs):
    native.filegroup(name = name + "_a", visibility = visibility, **kwargs)
    r = native.filegroup(name = name + "_b", srcs = [name + "_a"])
#   ^ type: NoneType
    e = native.existing_rule(name + "_a")
    k = e["kind"]
#   ^ type: string
    all_ = native.existing_rules()
    keys = [x for x in all_]
    first = keys[0]
#   ^ type: string
    p = native.package_name()
#   ^ type: string
    repo = native.repository_name()
#   ^ type: string
    rel = native.package_relative_label(":x")
#   ^ type: Label
    n = native.existing_rule("ghost")
#   ^ type: NoneType
