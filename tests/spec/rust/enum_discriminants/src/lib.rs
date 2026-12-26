// items/enumerations: implicit discriminants count up and must be distinct.
pub enum Ok1 {
    A = 1,
    B,
    C = 10,
}
pub fn go() -> u8 {
    Ok1::B as u8
}
pub enum Dup { // ERROR discriminant value used twice
    A = 1,
    B = 0,
    C,
}
#[repr(u8)]
pub enum Big {
    A = 255,
    B, // ERROR enum discriminant overflowed
}
