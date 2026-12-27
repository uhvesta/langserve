# gap (tornado): re-exported generic class alias preserves type args (Future[None] vs bare Future)
from concurrent import futures

Future = futures.Future

def make() -> Future[None]:
    f: Future[None] = Future()
    return f
