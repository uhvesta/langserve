# simple_stmts 7.11: with as, only the alias is bound
import pkg.sub as ps
from pkg import sub as other

ps.f() + other.f()
sub.f()  # ERROR! the original name is not bound
