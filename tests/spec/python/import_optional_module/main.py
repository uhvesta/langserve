# `import ssl` that may fail: what the module has is known, and None is a fault of its own.
try:
    import ssl
except ImportError:
    ssl = None


def context(version):
    made = ssl._create_default_https_context()  # ERROR may be None
    print(made)
#         ^ type: made: SSLContext
    if ssl is not None:
        kinds = (ssl.SSLContext, bool)
        print(kinds)
#             ^ type: kinds: tuple[type[SSLContext], type[bool]]


if ssl is not None:
    KINDS = (ssl.SSLContext, bool)
else:
    KINDS = (bool,)
print(KINDS)
