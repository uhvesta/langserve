enum ParseError: Error {
    case invalid
    case overflow
}

protocol Accumulator {
    associatedtype Value
    var count: Int { get }
    func current() -> Value
    //   ^ type: Self.Value
    //   ^ def: 9
}

extension Accumulator {
    func pair() -> (first: Self, count: Int) {
        // ^ type: (first: Accumulator, count: Int)
        // ^ def: 15
        return (first: self, count: count)
        //                          ^ type: Int
        //                          ^ def: 8
    }
}

struct Bag<T>: Accumulator {
    enum Mode {
        case fast
        case safe
    }

    typealias Value = T
    let item: T
    var count = 1
    //  ^ type: Int
    //  ^ def: 32
    let mode: Mode

    init?(item: T, valid: Bool) {
    // ^ type: Bag<T>?
    // ^ def: 37
        if !valid {
            return nil
        }
        self.item = item
        self.mode = .safe
    }

    func current() -> T {
        return item
    }
}

func checkBag(_ b: Bag<Int>) throws(ParseError) -> (value: Int, mode: Bag<Int>.Mode) {
    // ^ type: ParseError (declared)
    // ^ def: 52
    //             ^ def: 24
    //                                ^ def: 1
    //                                                                         ^ def: 25
    if b.count < 0 {
        throw .invalid
    }
    return (value: b.current(), mode: b.mode)
}

func demo() {
    let maybeBag = Bag<Int>(item: 42, valid: true)
    //             ^ def: 24
    let mode: Bag<Int>.Mode = .fast
    //                 ^ def: 25
    if let bag = maybeBag {
        let p = bag.pair()
        let c = bag.count
        let v = bag.current()
        _ = (p, c, v, mode)
    }
}
