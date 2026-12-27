# instance attributes whose class inherits from an unresolved base keep their class type
from _missing_base import ExternalBase  # type: ignore[import-not-found]

class PluginMgr(ExternalBase):
    def register(self, x: object) -> None: ...

class Config:
    def __init__(self, pm: PluginMgr) -> None:
        self.pm = pm

def get_pm(c: Config) -> PluginMgr:
    pm = c.pm
    print(pm)
         #^ type: PluginMgr
    return pm
