# Repository rules: a repository generated from attributes.
def _impl(rctx):
    n = rctx.name
    w = rctx.original_name
    c = rctx.attr.content
    p = rctx.path(".")
    rctx.file("BUILD", "exports_files(['data.txt'])\n")
    rctx.file("data.txt", c)
    ok = rctx.path("data.txt").exists

data_repo = repository_rule(
    implementation = _impl,
    attrs = {"content": attr.string(default = "x"), "deps": attr.label_list()},
)
