import typing as t

if t.TYPE_CHECKING:
    import typing_extensions as te

SEQ: "te.Literal['\\n', '\\r\\n', '\\r']" = "\n"


def f(s: "te.Literal['\\n', '\\r\\n', '\\r']") -> None: ...


for q in "\r", "\r\n", "\n":
    f(q)
