# overriding an unannotated base method or property accepts any return type
class BaseCreds:
    def __init__(self) -> None:
        self._scopes = None

    def get_info(self):
        return None

    def refresh(self, request):
        raise NotImplementedError()

    @property
    def scopes(self):
        return self._scopes

class SubCreds(BaseCreds):
    def get_info(self) -> dict[str, str] | None:
        return {"a": "b"}

    async def refresh(self, request) -> None:
        pass

    @property
    def scopes(self) -> list[str]:
        return []
