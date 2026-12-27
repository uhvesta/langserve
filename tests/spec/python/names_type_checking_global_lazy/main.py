# lazy __getattr__ global assignment keeps jump-to-def on the TYPE_CHECKING import target
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from worker import LazyWorker
                      #^ def: worker.py:2

def __getattr__(name: str) -> object:
    global LazyWorker
          #^ def: worker.py:2
    if name == "LazyWorker":
        from worker import LazyWorker as lw
        LazyWorker = lw
        return lw
    raise AttributeError(name)
