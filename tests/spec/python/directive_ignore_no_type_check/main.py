# directives type ignore comments and no_type_check
from typing import no_type_check

a: int = "x"  # type: ignore


@no_type_check
def f() -> None: ...


b: int = "y"  # ERROR still checked outside the ignored line
f()
