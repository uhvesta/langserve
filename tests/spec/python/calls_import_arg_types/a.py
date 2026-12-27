# calls: __import__ evaluates argument expressions for hover/types
def f() -> None:
    for package in ("urllib3", "idna"):
        _ = __import__(package)
#                      ^ type: variable package: Literal['urllib3', 'idna']
