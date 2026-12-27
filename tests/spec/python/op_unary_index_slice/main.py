# datamodel 3.3.7 emulating container types: __getitem__, __setitem__, __neg__ and slices
class Grid:
    def __getitem__(self, key: tuple[int, int]) -> str:
        return ""

    def __setitem__(self, key: int, value: str) -> None: ...

    def __neg__(self) -> int:
        return 0


g = Grid()
g[1, 2].upper()
g[0] = "a"
(-g).bit_length()
g["a"]  # ERROR key must be a pair
g[0] = 1  # ERROR value must be str
del g[0]  # ERROR no __delitem__
+g  # ERROR no __pos__
~1.5  # ERROR! float cannot be inverted
[1, 2][1:].append(3)
"abc"["a":]  # ERROR slice bounds must be int
