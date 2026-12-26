class Codes(dict):
    pass


codes = Codes()
for name, n in {"ok": 200}.items():
    setattr(codes, name, n)
