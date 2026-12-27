# PEP 750 t-string edge cases: empty, raw backslash, comments, nested quotes, escaped braces, format specs
import string.templatelib

def f(x: int, y: int, d: dict[str, int]) -> None:
    t0 = t""
    print(t0)
    #     ^ type: Template
    t1 = rt"\{x}\n"
    print(t1)
    #     ^ type: Template
    t2 = t"{x # comment
}"
    print(t2)
    #     ^ type: Template
    t3 = t"{d['k']}"
    print(t3)
    #     ^ type: Template
    t4 = t"{{{x}}}"
    print(t4)
    #     ^ type: Template
    t5 = t"{x!s:>3}-{y!a:<4}"
    print(t5)
    #     ^ type: Template
    c = string.templatelib.convert(x, "r")
    print(c)
    #     ^ type: str
