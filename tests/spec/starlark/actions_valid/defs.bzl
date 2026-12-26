# ctx.actions: files, Args and runfiles.
def _impl(ctx):
    out = ctx.actions.declare_file(ctx.label.name + ".out")
#   ^ type: File
    d = ctx.actions.declare_directory(ctx.label.name + ".d")
    args = ctx.actions.args()
#   ^ type: Args
    args.add("-o", out)
    args.add_all(ctx.files.srcs, format_each = "--src=%s")
    args.add_joined("--all", ctx.files.srcs, join_with = ",")
    ctx.actions.run_shell(
        outputs = [out, d],
        inputs = depset(ctx.files.srcs),
        command = "true",
        arguments = [args, "lit"],
    )
    p = out.path
#   ^ type: string
    e = out.extension
#   ^ type: string
    x = out.is_source
#   ^ type: bool
    rf = ctx.runfiles(files = [out])
#   ^ type: runfiles
    merged = rf.merge(ctx.runfiles(ctx.files.srcs))
    out_group = OutputGroupInfo(extra = depset([d]))
    return [DefaultInfo(files = depset([out]), runfiles = merged), out_group]

gen = rule(implementation = _impl, attrs = {"srcs": attr.label_list(allow_files = [".txt"])})
