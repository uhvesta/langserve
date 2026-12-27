PkgGroup = provider(fields = ["pkg_files"])
PkgFiles = provider(fields = ["entry_type"])

def check_media(manifest):
    m = manifest
#   ^ type: dict
    if "mediaType" in m:
        return m["mediaType"]
    return ""

def check_union(flag):
    df = PkgFiles(entry_type = "file") if flag else struct(link_to = "a")
    et = df.entry_type if hasattr(df, "entry_type") else "other"
#   ^ type: string
    return et

def _impl(ctx):
    files = []
    if ctx.attr.prefix:
        for (pfi, origin) in ctx.attr.dep[PkgGroup].pkg_files:
            o = origin
#           ^ type: Label
            files.append((pfi, o))
    files.append((PkgFiles(entry_type = "file"), ctx.label))
    return [PkgGroup(pkg_files = files), DefaultInfo()]

r = rule(
    implementation = _impl,
    attrs = {
        "prefix": attr.string(),
        "dep": attr.label(),
    },
)
