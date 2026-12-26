# config_setting: an unknown option.
config_setting(name = "x", values = {"no_such_flag": "1"})  # ERROR unknown option
filegroup(name = "y", srcs = select({":x": [], "//conditions:default": []}))  # ERROR unknown option in condition
