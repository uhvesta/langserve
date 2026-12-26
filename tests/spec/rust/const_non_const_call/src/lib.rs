// const_eval: a constant may call only const functions.
pub fn plain() -> u8 {
    1
}
pub const A: u8 = plain(); // ERROR cannot call non-const function
pub const fn f() -> u8 {
    plain() // ERROR cannot call non-const function
}
pub const B: String = String::new();
pub const C: Vec<u8> = vec![1]; // ERROR allocations are not allowed in constants
