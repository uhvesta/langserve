import bench
from bench import go

print(bench.go(), go())


def later():
    bench.stop()  # ERROR!
