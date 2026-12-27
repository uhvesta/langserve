load("@bazel_features//:features.bzl", "bazel_features")

def _flags():
    f_cc = bazel_features.cc.cc_common_is_in_rules_cc
#   ^ type: bool
    f_ext = bazel_features.external_deps.extension_metadata_has_reproducible
#   ^ type: bool
    f_tc = bazel_features.toolchains.has_default_test_toolchain_type
#   ^ type: bool
    f_rules = bazel_features.rules.permits_treeartifact_uplevel_symlinks
#   ^ type: bool
    f_apple = bazel_features.apple.xcode_config_migrated
#   ^ type: bool
    f_flags = bazel_features.flags.allow_unresolved_symlinks
#   ^ type: bool
    return [f_cc, f_ext, f_tc, f_rules, f_apple, f_flags]

FLAGS = _flags()

def _expand(image, expander):
    p = image.path
#   ^ type: string
    out = [p]
    for f in expander.expand(image):
        rel = f.tree_relative_path
#       ^ type: string
        out.append(rel)
    return out

def _impl(ctx):
    args = ctx.actions.args()
    args.add_all(ctx.files.images, map_each = _expand)
    ti = platform_common.ToolchainInfo(foo = 1)
#   ^ type: ToolchainInfo
    v = ti.foo
#   ^ type: int
    return [ti, DefaultInfo()]

r = rule(implementation = _impl, attrs = {"images": attr.label_list(allow_files = True)})
