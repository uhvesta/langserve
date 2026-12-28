use deep::{Parser, parse};
//                 ^ def: ../../ra_ap_deep/src/lib.rs:2
pub fn go() -> Parser {
    let bad: u8 = parse(); // ERROR it gives a Parser
    let _ = bad;
    parse()
}
