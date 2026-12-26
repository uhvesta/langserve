// items/functions, expressions/return: every exit must produce the declared type.
pub fn a(x: u8) -> u8 { // ERROR mismatched types
    x;
}
pub fn b(x: u8) {
    x // ERROR mismatched types
}
pub fn c(x: u8) -> String {
    if x > 0 {
        return; // ERROR return without a value
    }
    String::new()
}
pub fn d(x: u8) -> u16 {
    return x; // ERROR mismatched types
}
