# typeshed @disjoint_base classes preserve their methods and signatures
import ssl
def f(ctx: ssl.SSLContext) -> None:
    ctx.load_default_certs()
