func replace(_ s: String, _ a: String, _ b: String) -> String {
    var out = ""
    var i = s.startIndex
    while i < s.endIndex {
        if !a.isEmpty, s[i...].hasPrefix(a) {
            out += b
            i = s.index(i, offsetBy: a.count)
        } else {
            out.append(s[i])
            i = s.index(after: i)
        }
    }
    return out
}

func fmt(_ reason: String?) -> String { "failed(reason: \(reason.map { "Optional(\"\($0)\")" } ?? "nil"))" }

func quote(_ s: String) -> String { "'\(replace(s, "'", "'\"'\"'"))'" }

func jsonStr(_ s: String) -> String { "\"\(replace(replace(s, "\\", "\\\\"), "\"", "\\\""))\"" }

func rawAndMultiline(_ name: String, _ count: Int) -> (String, String) {
    let raw = #"raw \#("nested") \#(name)"#
    let multi = """
    name: \(name)
    nested: "\("count=\(count)")"
    """
    return (raw, multi)
}

func parensAndComments(_ x: Int) -> String {
    "val=\(/* c */ (1 + 2)) nested=\((x + (1 + 2)))"
}

func exercise() {
    let a = fmt("bad")
    let b = quote("it's ok")
    let c = jsonStr("a\\b\"c")
    let (d, e) = rawAndMultiline("item", 3)
    let f = parensAndComments(4)
    rawEdgeCases()
    _ = (a, b, c, d, e, f)
}

func rawEdgeCases() {
    let emptyQuoted = #""""#
    let quoteX = #"""x"#
    let oneQuote = #""-""#
    let blockComment = #/\/\*[\s\S]*?\*\//#
    let lineComment = #/--[^\n]*/#
    _ = (emptyQuoted, quoteX, oneQuote, blockComment, lineComment)
}
