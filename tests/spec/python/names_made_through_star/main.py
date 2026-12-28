import lib
import shut
import uses_star
import _made
import _plain
import _sum

print(lib.add(1, 2), lib.one(), _made.sub(1, 2), _sum.one())
print(shut.one(), shut.two())


def later():
    _plain.missing()  # ERROR!
