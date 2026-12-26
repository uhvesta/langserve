# compound_stmts 8.7: function definitions are statements and may be conditional
import sys

if sys.version_info >= (3, 8):
    def parse(s: str) -> int:
        return int(s)
else:
    def parse(s: str) -> str:
        return s


parse("1").bit_length()
parse("1").upper()  # ERROR int has no upper
