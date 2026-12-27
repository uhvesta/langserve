# a call to a function shadowed by a dead win32 import resolves to the live local def
import sys

if sys.platform.startswith("win"):
    from win_helper import get_stream
else:
    def get_stream() -> int:
        return 0

x = get_stream()
   #^ def: 7
