# annotations type and annotation expressions: values that are not types
import math

var = 1


def a(x: var) -> None: ...  # ERROR variable as type


def b(x: math) -> None: ...  # ERROR module as type


def c(x: [int]) -> None: ...  # ERROR list display as type


def d(x: 1) -> None: ...  # ERROR literal int as type


def e(x: int if var else str) -> None: ...  # ERROR conditional as type
