# directives TYPE_CHECKING: an import used only for annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models import User


def greet(u: "User") -> str:
    return u.name.upper() + u.age.upper()  # ERROR int has no upper
