from lib import record

@record(frozen=True, slots=True)
class P:
    x: int
    y: int = 0
P(1)
P(1).__replace__
P.__slots__
P.__match_args__
P(1).x = 3  # ERROR
P()  # ERROR!
