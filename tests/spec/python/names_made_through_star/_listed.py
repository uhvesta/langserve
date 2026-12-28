"""What it lists is all that a star takes, whatever else it makes."""

__all__ = ["two"]


def two() -> int:
    return 2


globals()["three"] = two
