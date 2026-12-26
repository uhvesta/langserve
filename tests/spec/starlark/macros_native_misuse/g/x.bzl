# Macros: existing_rule returns a frozen view.
def f():
    r = native.existing_rule("a")
    r["name"] = "b"  # ERROR cannot mutate the view
