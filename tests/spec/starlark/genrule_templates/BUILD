# genrule: make variables in cmd are checked at analysis.
genrule(name = "ok", srcs = ["a.txt"], outs = ["o.txt"], cmd = "cat $(SRCS) > $@ $$HOME $(location a.txt)")
