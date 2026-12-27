# narrowing: `x in ("a", "b")` on an unannotated/Any variable narrows to Literal['a', 'b']
def f(self, name) -> None:
    if isinstance(self, BaseException) and name in ("__cause__", "__context__"):
        x = name
#       ^ type: variable x: Literal['__cause__', '__context__']
