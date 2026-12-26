// types/array: the length is a constant usize.
pub const N: u8 = 2;
pub fn bad() {
    let _: [u8; N] = [0; 2]; // ERROR mismatched types
}
pub fn not_const(n: usize) {
    let _ = [0u8; n]; // ERROR attempt to use a non-constant value
}
