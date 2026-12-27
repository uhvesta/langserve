# lambda values in a Mapping-annotated dict get parameter types even when another entry mismatches
from collections.abc import Callable, Mapping

def ok_fn(x: int, y: str) -> None:
    pass

def bad_fn(x: str) -> None:
    pass

HANDLERS: Mapping[str, Callable[[int, str], None]] = {
    "bad": bad_fn,  # type: ignore[dict-item]
    "good": lambda a, b: None,
                  #^ type: int
}
