# captured outer local reassigned without annotation narrows properly inside nested def
def make(items: list[str]) -> object:
    chosen = None
    for s in items:
        if s:
            chosen = s
    def inner() -> str:
        if chosen:
            r = chosen
            print(r)
                 #^ type: str
            return r
        return ""
    return inner
