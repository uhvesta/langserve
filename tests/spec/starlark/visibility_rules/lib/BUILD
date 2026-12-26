# Visibility: package default, explicit lists and package groups.
package(default_visibility = ["//ok:__subpackages__"])

filegroup(name = "dflt")
filegroup(name = "priv", visibility = ["//visibility:private"])
filegroup(name = "pub", visibility = ["//visibility:public"])
filegroup(name = "one", visibility = ["//no:__pkg__"])
filegroup(name = "grp", visibility = [":g"])
package_group(name = "g", packages = ["//ok/...", "-//ok/deep"])
exports_files(["f.txt"], visibility = ["//visibility:private"])
filegroup(name = "sibling", srcs = [":priv", ":f.txt"])
