# genrule: a location that is not a prerequisite.
genrule(name = "x", outs = ["o"], cmd = "cat $(location //:a.txt) > $@")  # ERROR not a prerequisite
