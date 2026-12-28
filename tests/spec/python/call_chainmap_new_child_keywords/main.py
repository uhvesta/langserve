"""`new_child` takes keywords, which the stub leaves out."""
from collections import ChainMap

print(ChainMap({"b": 2}).new_child(b=20)["b"])  # ERROR~ not in the stub
