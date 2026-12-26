# Rules: providers, allow_files, allow_single_file and executable constraints.
Info = provider()

def _gives(ctx):
    return [Info()]

def _plain(ctx):
    return []

def _tool(ctx):
    f = ctx.actions.declare_file(ctx.label.name)
    ctx.actions.write(f, "", is_executable = True)
    return [DefaultInfo(executable = f)]

def _consumer(ctx):
    v = ctx.executable.run
#   ^ type: File
    return []

gives = rule(implementation = _gives)
plain = rule(implementation = _plain)
tool = rule(implementation = _tool, executable = True)

consumer = rule(
    implementation = _consumer,
    attrs = {
        "info": attr.label(providers = [Info]),
        "src": attr.label(allow_files = [".cc", ".h"]),
        "one": attr.label(allow_single_file = True),
        "run": attr.label(executable = True, cfg = "exec"),
        "any": attr.label_list(allow_files = True),
        "rules_only": attr.label_list(),
    },
)
