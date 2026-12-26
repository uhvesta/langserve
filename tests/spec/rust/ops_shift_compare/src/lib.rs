// expressions/operator: shifts allow any integer width on the right, other operators do not.
pub fn go(a: u64, b: u8, c: i32) -> u64 {
    let x = a << b;
//      ^ type: u64
    let y = b >> c;
//      ^ type: u8
    let z = a & u64::from(b);
    x + u64::from(y) + z
}
pub fn bad(a: u64, b: u8) -> u64 {
    a * b // ERROR mismatched types
}
pub fn chain(a: u8) -> bool {
    a && true // ERROR mismatched types
}
