# relative import with ellipsis (...) reaches grandparent package
from pkg.a.b.sub import greet

greet().upper()
