# BUILD functions: package(), exports_files, package_group and friends.
package(default_visibility = ["//visibility:public"])

licenses(["notice"])

exports_files(["a.txt"], visibility = ["//:friends"])

package_group(name = "friends", packages = ["//use/..."], includes = [":more"])

package_group(name = "more", packages = ["//other"])

N = package_name()
R = repository_name()
L = package_relative_label(":x")
E = existing_rules()
alias(name = "al", actual = ":a.txt")
