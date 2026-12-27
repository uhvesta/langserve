# functions defined inside try: do not report possibly-unbound on sibling try-only imports/defs
try:
    import _nonexistent_optional_z3 as z3
    HAS_Z3 = True

    def make_expr(x: int) -> object:
        if x <= 0:
            return z3.Int(0)
        return make_expr(x - 1)
except ImportError:
    HAS_Z3 = False
