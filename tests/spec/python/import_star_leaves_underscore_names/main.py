"""`_models` stays the submodule: a star import leaves names with `_` out."""
from lib import models as _models

print(_models._models.Hidden().b)
#                              ^ type: int


def later():
    _models._models.Gone  # ERROR!
