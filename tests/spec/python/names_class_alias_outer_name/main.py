# a class attribute X = X reads X from the enclosing scope, not itself
class Interrupted(Exception):
    pass

class Session:
    Interrupted = Interrupted
                 #^ def: 2
