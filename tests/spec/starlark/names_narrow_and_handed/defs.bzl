# Narrowing and handedness: config_setting, conditional rule impl, optional doc, OutputGroupInfo, timeout.
def declare_cfg(
    name,
    major,
    minor,
#   ^ type: string
    val,
#   ^ type: string
):
    native.config_setting(name = name, flag_values = {Label("//:BUILD"): major + "." + minor})
    native.config_setting(name = name + "_v", flag_values = {Label("//:BUILD"): val})

def _empty(ctx):
    return []

_r1 = rule(implementation = _empty, attrs = {"src": attr.label(allow_single_file = True)})
_r2 = rule(implementation = _empty, executable = True, attrs = {"src": attr.label(allow_single_file = True)})

def pick(name, src, flag = False):
#              ^ type: string
    impl = _r1
    if flag:
        impl = _r2
    impl(name = name, src = src)

def opt_doc(doc = None):
    d = doc
#   ^ type: NoneType | string
    return d

def _prod(ctx):
    f = ctx.actions.declare_file(ctx.label.name)
    ctx.actions.write(f, "ok")
    return [OutputGroupInfo(my_json = depset([f]))]

prod = rule(implementation = _prod)

def _cons(ctx):
    fs = ctx.attr.dep[OutputGroupInfo].my_json.to_list()
#                                      ^ type: depset
    return [DefaultInfo(files = depset(fs))]

cons = rule(implementation = _cons, attrs = {"dep": attr.label()})

def _pick_target(x):
    return x[0] if type(x) == "list" else x

def _test_impl(ctx):
    t = ctx.attr.timeout
#   ^ type: string
    _pick_target([t])
    exe = ctx.actions.declare_file(ctx.label.name + ".sh")
    ctx.actions.write(exe, "#!/bin/sh\n", is_executable = True)
    return [DefaultInfo(executable = exe)]

my_test = rule(implementation = _test_impl, test = True)
