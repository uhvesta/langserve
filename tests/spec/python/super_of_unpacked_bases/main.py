import sys
if sys.argv:
    bases = (ValueError, KeyError)
else:
    bases = (ValueError,)
class E(*bases):
    def __init__(self, k: int, e: Exception):
        super().__init__(k, e)
class F:
    def __init__(self, k: int):
        super().__init__(k)  # ERROR
