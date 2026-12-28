# Mirrors django/forms/fields.py:1241:
# A subclass accessing a parent `@property` via `self.choices` should get the
# property getter's return type (or assigned value), not the `property` descriptor object.


class ChoiceField:
    def _get_choices(self) -> list[tuple[str, str]]:
        return self._choices

    def _set_choices(self, value: list[tuple[str, str]]) -> None:
        self._choices = value

    choices = property(_get_choices, _set_choices)


class FilePathField(ChoiceField):
    def __init__(self) -> None:
        self.choices = []
        c = self.choices
#       ^ type: list[tuple[str, str]]
        c.append(("a", "b"))
