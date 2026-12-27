# version flag using sys.version_info[:2] selects the matching branch
import sys

PY_3_16_PLUS = sys.version_info[:2] >= (3, 16)

if PY_3_16_PLUS:
    def get_ann(x: int) -> int:
        return x
else:
    def get_ann(x: int) -> int:
        return x + 1

r = get_ann(1)
   #^ def: 10
