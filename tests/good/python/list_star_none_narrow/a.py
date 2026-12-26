from typing import Any, Optional, Sequence


def f(value: Any, args: Optional[Sequence[Any]], context: Any) -> Any:
    args = [value, *(args if args is not None else ())]
    args.insert(0, context)
    return args
