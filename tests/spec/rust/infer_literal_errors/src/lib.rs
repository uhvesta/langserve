// expressions/literal: an integer literal is not a float, and negation needs a signed type.
pub fn a() -> f64 {
    1 // ERROR mismatched types
}
pub fn b() -> u8 {
    -1 // ERROR cannot apply unary minus
}
pub fn c() {
    let x: u32 = 1.0; // ERROR mismatched types
}
pub fn d(x: u8, y: u16) -> u16 {
    x + y // ERROR mismatched types
}
