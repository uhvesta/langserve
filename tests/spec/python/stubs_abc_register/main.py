# collections.abc ABCs expose ABCMeta.register and enforce abstract methods
from collections.abc import Mapping, MutableMapping, Sequence, MutableSequence, Set, MutableSet

class CustomMap:
    pass

@Mapping.register
class RegisteredMap:
    pass

@MutableMapping.register
class RegisteredMutableMap:
    pass

Sequence.register(CustomMap)
MutableSequence.register(CustomMap)
Set.register(CustomMap)
MutableSet.register(CustomMap)

class IncompleteMap(Mapping[str, int]):
    pass

def bad() -> IncompleteMap:
    return IncompleteMap()  # ERROR! abstract
