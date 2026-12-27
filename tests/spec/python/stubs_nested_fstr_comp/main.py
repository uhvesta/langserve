# PEP 701: nested f-strings inside comprehensions do not leak inner field runs
def fmt(unknown: list[str], num_args: int) -> str:
    a = f'bad: {", ".join([f"{k!r}" for k in unknown])}'
    b = f"{', '.join(f'_T{i}' for i in range(num_args))}"
    return a + b
