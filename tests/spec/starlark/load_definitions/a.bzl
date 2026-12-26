# Name resolution: a module that binds two globals from what it loads.
load(":lib.bzl", _helper = "helper", _other = "other")

helper = _helper
#        ^ def: 2
other = _other
