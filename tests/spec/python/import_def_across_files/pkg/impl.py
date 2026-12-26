# implementation
class Widget:
    """A widget."""

    count = 0


    def size(self) -> int:
        return self.count




def build() -> Widget:
    return Widget()
