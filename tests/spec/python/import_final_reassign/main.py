# qualifiers Final: an imported Final name stays final
from consts import LIMIT, plain

plain = 2
LIMIT = 2  # ERROR cannot assign to final
