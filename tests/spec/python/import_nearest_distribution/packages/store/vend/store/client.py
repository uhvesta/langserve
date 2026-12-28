"""`vend` has no __init__.py: it is shared by distributions. The copy of an old version among the test
data of another package is not the one that is meant."""
from vend.store.pagers import Pager
#                               ^ def: pagers.py:1

print(Pager([1], retry=2).items)
