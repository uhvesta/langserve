# Name resolution: where loaded, aliased, parameter and local names lead.
load(":a.bzl", "helper", renamed = "other")

V = [helper(1), renamed()]
#    ^ def: lib.bzl:4
