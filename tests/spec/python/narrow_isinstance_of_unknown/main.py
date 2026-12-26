from nope import Http

def f(e: Exception, k: type[Exception]):
    if isinstance(e, Http):
        e
       #^ type: Exception
    e
   #^ type: Exception
    if issubclass(k, Http):
        return
    k
   #^ type: type[Exception]
