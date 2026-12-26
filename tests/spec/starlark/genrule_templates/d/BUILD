# genrule: $< wants exactly one source.
genrule(name = "x", outs = ["o"], cmd = "cat $< > $@")  # ERROR no single source
