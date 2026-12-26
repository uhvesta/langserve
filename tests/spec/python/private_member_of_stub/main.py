# a stub does not list what is private
from http.cookiejar import Cookie
def f(c: Cookie) -> object:
    return c._rest
