# a reassigned parameter still resolves its definition to the parameter declaration
import sys

def cap(workers: int) -> int:
    if sys.platform == "win32":
        workers = min(workers, 60)
    return workers
          #^ def: 4
