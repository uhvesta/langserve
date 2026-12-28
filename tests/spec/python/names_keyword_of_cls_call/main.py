class Ctx:
    def __init__(self, app, *, request: "int | None" = None) -> None:
        self.request = request

    @classmethod
    def make(cls, app):
        return cls(app, request=app)
        #               ^ type: int | None
        #               ^ def: 2

    def copy(self, app):
        return self.__class__(app, request=app)
        #                          ^ type: int | None
