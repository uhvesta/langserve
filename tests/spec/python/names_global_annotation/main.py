# a global statement inside a function keeps the module annotation type (including | None)
_cached: int | None = None

def get_val() -> int:
    global _cached
          #^ type: int | None
    if _cached is None:
      #^ type: int | None
        _cached = 1
    return _cached
