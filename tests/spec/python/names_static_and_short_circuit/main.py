# static false left operand of `and` suppresses diagnostics on the dead right operand
import asyncio
import sys

def check_loop() -> int:
    if sys.platform.startswith("win") and not isinstance(asyncio.get_event_loop(), asyncio.ProactorEventLoop):
        return 1
    return 0
