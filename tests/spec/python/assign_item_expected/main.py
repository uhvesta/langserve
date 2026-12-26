from collections import defaultdict, deque

conns: defaultdict[str, deque[tuple[str, float]]] = defaultdict(deque)
conns["a"] = deque([("x", 123)])
conns["a"] = deque([("x", "y")])  # ERROR
