def field(default=None):
    return default


def model(cls):
    def init(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)

    cls.__init__ = init
    return cls
