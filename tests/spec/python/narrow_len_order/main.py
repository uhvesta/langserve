def f(ad: tuple[bytes, int] | tuple[bytes, int, int, int]):
    ad[3]  # ERROR
    if len(ad) > 3 and ad[3]:
        pass
    if len(ad) >= 3:
        ad[3]
    else:
        ad[3]  # ERROR
    if len(ad) < 3:
        return
    ad[3]
