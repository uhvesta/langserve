def _r(ctx):
    out = ctx.actions.declare_file(ctx.label.name + ".txt")
    ctx.actions.write(out, "")
    if out.short_path != "p/a.txt" or out.is_directory:
        fail("short_path of what is made")  # not reached
    f = ctx.files.srcs[0]
    if f.short_path != "p/s.txt" or f.path != "p/s.txt" or f.dirname != "p" or f.is_directory:
        fail("a source file")  # not reached
    if DefaultInfo not in ctx.attr.srcs[0]:
        fail("every target has it")  # not reached
    names = [x.short_path for x in ctx.attr.srcs[0][DefaultInfo].files.to_list()]
    names[2]  # ERROR there is one
    return DefaultInfo(files = depset([out]))

r = rule(_r, attrs = {"srcs": attr.label_list(allow_files = True)})
