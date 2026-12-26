// patterns, struct and tuple struct patterns: field names and counts are checked.
pub struct S {
    pub a: u8,
    pub b: u8,
}
pub struct T(pub u8, pub u8);
pub fn a(s: S) {
    let S { a } = s; // ERROR pattern does not mention field
}
pub fn b(s: S) {
    let S { c, .. } = s; // ERROR no field
}
pub fn c(t: T) {
    let T(x) = t; // ERROR this pattern has 1 field
}
pub fn d(t: T) {
    let T(x, .., y) = t;
    let z: u8 = x + y;
}
