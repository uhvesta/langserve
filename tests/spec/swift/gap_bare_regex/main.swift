// Reproduces the Swift 5.7 bare `/.../` regex literal gap
// (from swift-nio/dev/stackdiff/.../BPFTraceParser.swift).

struct TraceParser {
    static var allocationsRegex: Regex<(Substring, Substring)> {
        /^]: (\d+)$/
    }
}
