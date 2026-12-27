# platform-guarded alias import resolves go-to-definition to the live branch
import sys

def f() -> IOStatistics: ...
#          ^ def: e.py:1

if sys.platform == "win32":
    from w import WinStat as IOStatistics
elif sys.platform == "linux":
    from e import EpollStat as IOStatistics
