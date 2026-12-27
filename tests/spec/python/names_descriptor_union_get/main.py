# descriptor __get__ is applied even when a class attribute is unioned with an instance assignment
from typing import Any, overload

class GetItemProp:
    @overload
    def __get__(self, instance: None, owner: type[Any]) -> "GetItemProp": ...
    @overload
    def __get__(self, instance: Any, owner: type[Any]) -> list[int]: ...
    def __get__(self, instance: Any, owner: type[Any]) -> Any:
        return [1]

class Group:
    tasks = GetItemProp()
    def __init__(self, tasks: list[int]) -> None:
        self.tasks = tasks

def first_task(g: Group) -> int:
    ts = g.tasks
   #^ type: list[int]
    return ts[0]
