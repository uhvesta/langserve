# Rules: what a label attribute accepts.
load(":defs.bzl", "consumer", "gives", "plain", "tool")

exports_files(["a.py"])

gives(name = "good")
plain(name = "bare")
tool(name = "bin")
consumer(name = "ok", info = ":good", src = "a.cc", one = "a.cc", run = ":bin", any = [":bare", "a.cc"])
