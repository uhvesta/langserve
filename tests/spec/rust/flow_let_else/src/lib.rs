// statements, let else: bindings last after the statement and the else block must diverge.
pub fn ok(o: Option<u8>) -> u8 {
    let o = {
//      ^ type: u8
        let Some(o) = o else {
            let fallback = o;
            return 0;
        };
        o
    };
    o
}
pub fn bad(o: Option<u8>) {
    let Some(x) = o else { // ERROR else block does not diverge
        0;
    };
}
