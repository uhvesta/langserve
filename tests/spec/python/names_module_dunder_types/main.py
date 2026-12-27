# module dunder attributes resolve through types.ModuleType
import json

n = json.__name__
print(n)
     #^ type: str
p = json.__file__
print(p)
     #^ type: str
