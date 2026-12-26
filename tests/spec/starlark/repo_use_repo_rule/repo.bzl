# Repository rules: a repository generated from attributes.
def _impl(rctx):
    n = rctx.name
#   ^ type: string
    w = rctx.original_name
#   ^ type: string
    c = rctx.attr.content
#   ^ type: string
    p = rctx.path(".")
#   ^ type: path
    rctx.file("BUILD", "exports_files(['data.txt'])\n")
    rctx.file("data.txt", c)
    ok = rctx.path("data.txt").exists
#   ^ type: bool

data_repo = repository_rule(
    implementation = _impl,
    attrs = {"content": attr.string(default = "x"), "deps": attr.label_list()},
)
