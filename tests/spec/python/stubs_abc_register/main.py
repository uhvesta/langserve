# collections.abc ABCs expose ABCMeta.register and enforce abstract methods
from collections.abc import (
    AsyncGenerator,
    AsyncIterable,
    AsyncIterator,
    Awaitable,
    Buffer,
    Collection,
    Container,
    Coroutine,
    Generator,
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    MutableSet,
    Sequence,
    Set,
)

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
Iterable.register(CustomMap)
Iterator.register(CustomMap)
Container.register(CustomMap)
Collection.register(CustomMap)
Awaitable.register(CustomMap)
Coroutine.register(CustomMap)
AsyncIterable.register(CustomMap)
AsyncIterator.register(CustomMap)
AsyncGenerator.register(CustomMap)
Generator.register(CustomMap)
Buffer.register(CustomMap)

class IncompleteMap(Mapping[str, int]):
    pass

def bad() -> IncompleteMap:
    return IncompleteMap()  # ERROR abstract
