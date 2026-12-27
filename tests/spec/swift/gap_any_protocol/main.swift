// Reproduces the swift-argument-parser CompletionsGenerator.command `any` protocol
// existential metatype gap. Uses `any Command.Type` as required in Swift 6 mode.

protocol Command {
    static var name: String { get }
}

struct Generator {
    let explicit: any Command.Type
    let implicit: (any Command.Type)?
}
