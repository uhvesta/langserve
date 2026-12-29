# The library that is depended on.
java_library(
    name = "lib",
    srcs = ["com/x/Main.java"],
#            ^ def: com/x/Main.java:1
    visibility = ["//visibility:public"],
)

java_library(
    name = "up",
    exports = [":lib"],
    visibility = ["//visibility:public"],
)
