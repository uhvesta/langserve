# Module extensions: tags from every module that uses the extension, root first.
def _repo(rctx):
    rctx.file("BUILD", "exports_files(['names.bzl'])\\n")
    rctx.file("names.bzl", "NAMES = %r\\n" % rctx.attr.names)

hub = repository_rule(implementation = _repo, attrs = {"names": attr.string_list()})

def _impl(mctx):
    names = []
    for mod in mctx.modules:
        for t in mod.tags.item:
            names.append(mod.name + ":" + t.name)
    hub(name = "hub", names = names)

items = module_extension(implementation = _impl, tag_classes = {"item": tag_class(attrs = {"name": attr.string()})})
