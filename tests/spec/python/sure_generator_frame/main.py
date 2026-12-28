"""What a generator expression makes has `gi_frame`; `typing.Generator` need not."""
old = ((i,) for i in range(3))
old.close()
print(old.gi_frame)  # ERROR~ typing.Generator has none


def later():
    old.gone  # ERROR!
