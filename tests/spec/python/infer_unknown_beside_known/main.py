# a result with a part that is not known says nothing, however it came to be worked out
class P:
    @property
    def closed(self):
        return not self.file or self.file.closed  # ERROR nothing sets `file`

    def readable(self) -> None:
        if not self.closed:
            a: bytes = 3  # ERROR this is reached
            print(a)
