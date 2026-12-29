# `main_class` and `test_class` name Java classes. com.x.Main is there three times: the one meant is
# compiled by the rule itself, or by what it depends on.
load("//macro:defs.bzl", "my_binary")

java_binary(
    name = "tool",
    srcs = glob(["src/main/java/**/*.java"]),
    main_class = "com.x.Main",
#                 ^ def: src/main/java/com/x/Main.java:4
    deps = ["//lib"],
#            ^ def: ../lib/BUILD:2
)

java_binary(
    name = "far",
    main_class = "com.x.Main",
#                 ^ def: ../lib/com/x/Main.java:4
    runtime_deps = [":between"],
)

alias(name = "between", actual = "//lib:up")

java_binary(
    name = "inner",
    main_class = select({
        "//conditions:default": "com.x.Only$Nested",
#                                ^ def: src/main/java/com/x/Only.java:4
    }),
    runtime_deps = [":tool"],
)

java_test(
    name = "Only",
#           ^ def: src/main/java/com/x/Only.java:3
    srcs = ["src/main/java/com/x/Only.java"],
)

java_test(
    name = "t",
    srcs = ["src/main/java/com/x/Only.java"],
    test_class = "com.x.Only",
#                 ^ def: src/main/java/com/x/Only.java:3
)

my_binary(
    name = "made",
    main_class = "com.m.App",
#                 ^ def: ../macro/com/m/App.java:3
)
