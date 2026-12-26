# Load statements: a relative load resolves against the loading file's package.
load(":sub/more.bzl", "MORE")

VALUE = MORE + "!"
X = [VALUE]
Y = [X[0]]
#    ^ type: list
