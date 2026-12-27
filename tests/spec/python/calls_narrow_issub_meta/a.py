# narrowing: issubclass(..., Base) else branch preserves metaclass members instead of dropping them
class SchemaMeta(type):
    pass


class Schema(metaclass=SchemaMeta):
    pass


def f(nested: type[Schema] | SchemaMeta | str) -> None:
    if isinstance(nested, type) and issubclass(nested, Schema):
        a = nested
#       ^ type: variable a: type[Schema]
    elif not isinstance(nested, (str, bytes)):
        b = nested
#       ^ type: variable b: SchemaMeta
    else:
        c = nested
#       ^ type: variable c: str
