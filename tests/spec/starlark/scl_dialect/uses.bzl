load(":good.scl", "S", "pick")

INFO = provider(fields = ["x"])
TWO = pick(True)

def make(name):
    other = S.other
   #^ type: string
    kind = pick
   #^ type: function
    native.filegroup(name = name, tags = [other, type(kind)])
