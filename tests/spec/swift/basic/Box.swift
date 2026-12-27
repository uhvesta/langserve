protocol Container {
    associatedtype Item
    var count: Int { get }
    func get() -> Item
}

protocol EquatableBox: Container {
    func matches(other: Item) -> Bool
}

enum MyErr: Error {
    case empty
    case invalid(String)
}

struct Box<T>: Container {
    typealias Item = T
    let value: T
    var count = 1

    func get() -> T {
        return value
    }
}

extension Box: EquatableBox {
    func ext() -> Int {
        return count
    }

    func matches(other: T) -> Bool {
        return true
    }
}

func id<T>(_ x: T) -> T {
    return x
}

func risky(_ flag: Bool) throws(MyErr) -> Int {
    return 42
}

func legacy() throws -> String {
    return "ok"
}

func safe() throws(Never) -> Int {
    return 7
}
