# the format says what comes out
import struct
def f(data: bytes) -> None:
    a = struct.unpack("=LLsf", data)
    print(a)
         #^ type: tuple[int, int, bytes, float]
    b = struct.unpack(">4s2H?d", data)
    print(b)
         #^ type: tuple[bytes, int, int, bool, float]
    c, = struct.unpack_from("I", data)
    print(c)
         #^ type: int
