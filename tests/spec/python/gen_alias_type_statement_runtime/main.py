# aliases type statement: the alias object is not the aliased class
type Name = str

Name.upper  # ERROR TypeAliasType has no upper
Name()  # ERROR alias is not callable
isinstance("", Name)  # ERROR alias is not a class
ok: Name = "x"
ok.upper()
