# API types: dir(), native.subpackages(), cpp fragment, apple XcodeVersionConfig, AnalysisFailureInfo.
def _keys(s):
    return [k for k in dir(s)]
#           ^ type: string

def _subs():
    return [s for s in native.subpackages(include = ["**"])]
#           ^ type: string

def setup(name):
    _keys(name)
    _subs()

def _cpp(ctx):
    m = ctx.fragments.cpp.minimum_os_version()
#   ^ type: string
    return [DefaultInfo()] if m != None else []

cpp_rule = rule(implementation = _cpp, fragments = ["cpp"])

def _apple(ctx):
    xc = ctx.attr._xc[apple_common.XcodeVersionConfig]
#   ^ type: struct
    fn = xc.minimum_os_for_platform_type
#   ^ type: function
    return [DefaultInfo()] if fn else []

apple_rule = rule(implementation = _apple, attrs = {"_xc": attr.label(default = "//:BUILD")})

def _fail(dep):
    if AnalysisFailureInfo in dep:
#      ^ type: Provider
        for cause in dep[AnalysisFailureInfo].causes.to_list():
#           ^ type: AnalysisFailure
            msg = cause.message
#           ^ type: string
            return msg
    return ""

def _fail_impl(ctx):
    _fail(ctx.attr.dep)
    return []

fail_rule = rule(implementation = _fail_impl, attrs = {"dep": attr.label()})
