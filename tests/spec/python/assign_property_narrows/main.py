class C:
    _c: str | None = None
    @property
    def charset(self) -> str | None:
        return self._c
    @charset.setter
    def charset(self, v: str | None) -> None:
        self._c = v
    def f(self, t: str) -> bytes:
        t.encode(self.charset)  # ERROR
        if self.charset is None:
            self.charset = "utf-8"
        return t.encode(self.charset)
