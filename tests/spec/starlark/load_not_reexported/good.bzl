# Load statements: re-exporting needs a new global bound to the loaded value.
load(":base.bzl", _value = "value")

value = _value
also = _value + 1
