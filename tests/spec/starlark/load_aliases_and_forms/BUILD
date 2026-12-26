# Load statements: every label form of the module string, with and without aliases.
load(":lib.bzl", "f", g = "f")
load("//pkg:defs.bzl", "VALUE", OTHER = "VALUE")
load("@//pkg:sub/more.bzl", "MORE")
load("@@//pkg:sub/more.bzl", AGAIN = "MORE")
load("lib.bzl", h = "f")

R = f() + g() + h()
S = VALUE + OTHER + MORE + AGAIN
