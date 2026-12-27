import sys


class W:
    def go(self) -> None:
        _logger.info(json.dumps(sys.argv))


def main() -> None:
    global json, _logger
    import json
    import logging

    _logger = logging.getLogger("x")
    W().go()
