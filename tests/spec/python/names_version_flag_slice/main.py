# version flag using sys.version_info[:2] selects the matching branch
import sys

PY_3_14_PLUS = sys.version_info[:2] >= (3, 14)

if PY_3_14_PLUS:
    def get_ann(x: int) -> int:
        return x
else:
    def get_ann(x: int) -> int:
        return x + 1

r = get_ann(1)
   #^ def: 10
