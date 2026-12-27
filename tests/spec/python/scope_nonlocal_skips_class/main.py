# simple_stmts 7.13 nonlocal: class scopes are skipped when looking for the binding
def outer() -> None:
    class Holder:
        flag = 1

        def set(self) -> None:
            nonlocal flag  # ERROR! class attribute is not a nonlocal binding
            flag = 2
