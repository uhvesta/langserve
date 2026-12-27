# typeshed compression.zstd stub classes and functions
from compression.zstd import ZstdCompressor, decompress

comp = ZstdCompressor()
print(comp)
#     ^ type: ZstdCompressor
raw = decompress(b"")
print(raw)
#     ^ type: bytes
