# `()` as a default says nothing about how long the tuple is that comes in: the parameter is unknown.
def call(value=(), name=''):
#        ^ type: value: ?
    if len(value) == 2:
        first, second = value
        if isinstance(first, str):
            name = first
#           ^ type: name: str
            print(name)
#                 ^ type: name: str
    elif len(value) == 1:
        value, = value
        if isinstance(value, str):
            print(value)
#                 ^ type: value: str
    return name


def cats(categories=()):
    return categories and [str(c) for c in categories]
#                                          ^ type: categories: ?


call(('a', 'b'))
call(('a',), 'n')
cats(['a'])


def told(value: tuple[()] = ()):
    return value
#          ^ type: value: tuple[()]
