// Reproduces the _NIODataStructures _TinyArray<Element>.Index resolution gap:
// nested typealias on a generic struct referenced from an extension's nested type.

public struct TinyArray<Element> {
    var storage: [Element] = []
}

extension TinyArray {
    public typealias Index = Int

    public struct Iterator {
        var _index: Index

        public init(index: Index) {
            self._index = index
        }
    }
}
