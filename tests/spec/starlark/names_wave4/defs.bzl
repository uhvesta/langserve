load("@com_google_protobuf//bazel/common:proto_lang_toolchain_info.bzl", "ProtoLangToolchainInfo")

Info = provider(fields = ["x"])

_TT = "@rules_proto//proto:toolchain_type"

_TAGS = {"cgo": None}

def _ft(ctx, tt):
    return ctx.toolchains[tt].proto

def _narrow_prov(dep):
    if Info in dep:
        d = dep
#       ^ type: Target
        return d
    return None

def _filter_tags(xs):
    return [t for t in xs if t in _TAGS]
#                            ^ type: string

def _impl(ctx):
    pt = _ft(ctx, tt = _TT)
#   ^ type: struct
    pc = pt.proto_compiler
#   ^ type: FilesToRunProvider
    return [Info(x = pc)]

r = rule(implementation = _impl, attrs = {})
