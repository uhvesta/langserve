# Module extensions: tags become one hub repository.
def _repo(rctx):
    rctx.file("BUILD", "exports_files(['names.bzl', 'n.txt'])\n")
    rctx.file("n.txt", "")
    rctx.file("names.bzl", "NAMES = %r\n" % rctx.attr.names)

hub = repository_rule(implementation = _repo, attrs = {"names": attr.string_list()})

def _impl(mctx):
    names = []
    mods = mctx.modules
    for mod in mods:
        m = mod.name
        v = mod.version
        r = mod.is_root
        for t in mod.tags.lib:
            n = t.name
            c = t.count
            names.append("%s:%s%d" % (m, n, c))
            d = mctx.is_dev_dependency(t)
    hub(name = "hub", names = names)

libs = module_extension(
    implementation = _impl,
    tag_classes = {
        "lib": tag_class(attrs = {"name": attr.string(mandatory = True), "count": attr.int(default = 1)}),
        "flag": tag_class(),
    },
)
