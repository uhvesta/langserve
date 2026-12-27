# What values may be, found by running the file.
def _same(x, y):
    if x != y:
        fail("not the same")

OK = True
_same((-1) << 31, -2147483648)
_same(-5 >> 1, -3)
_same(-4 >> 1, -2)
_same(-1 >> 40, -1)
_same(int("0", 0), 0)
_same(int("00"), 0)
_same(int("0x10", 0), 16)
_same(len(range(-5, 5, 3)), 4)
_A = "%s %g" % (float("nan"), float("inf"))
_B = "%d" % 1.5
_C = range(0, (1 << 31) - 1)
_D = "" * (1 << 30)
_E = [float(".5"), float("1."), float("1.5e3"), float("-1.5")]
_F = range(5, -5, -1)
