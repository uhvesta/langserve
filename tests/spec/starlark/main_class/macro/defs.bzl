# A macro around java_binary.
def my_binary(name, main_class):
    native.java_binary(
        name = name,
        main_class = main_class,
        runtime_deps = ["//macro:m"],
    )
