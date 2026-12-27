# gap: rich/table.py:304,307 and rich/text.py:557 (style += ... pattern in flow.blood aug_stmt)
class Style:
    @classmethod
    def null(cls) -> "Style":
        return cls()

    def __add__(self, other: "Style | None") -> "Style":
        return self


def row_style(extra: Style | None, flag: bool) -> Style:
    style = Style.null()
    if flag:
        style += Style.null()
    if extra is not None:
        style += extra
    return style
