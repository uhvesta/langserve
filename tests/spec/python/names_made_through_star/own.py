"""What `vars()` gets at module level the module itself can use."""
for _n in ["left", "right"]:
    vars()[_n] = _n

print(left, right)
