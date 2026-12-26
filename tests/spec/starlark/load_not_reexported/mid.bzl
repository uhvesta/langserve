# Load statements: loads but does not bind a global.
load(":base.bzl", "value")

other = value
