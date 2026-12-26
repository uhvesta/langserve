// expressions/operator, casts: as allows numeric, enum and pointer casts but not through references.
#[derive(Clone, Copy)]
pub enum E {
    A,
    B = 5,
}
pub fn go(c: u8, f: f64) {
    let a = E::B as u8;
//      ^ type: u8
    let b = c as char;
//      ^ type: char
    let d = f as i32 as u64;
//      ^ type: u64
    let e = true as u8;
    let p = &c as *const u8 as usize;
//      ^ type: usize
}
pub fn bad_char(x: u32) -> char {
    x as char // ERROR only u8 can be cast as char
}
pub fn bad_bool(x: u8) -> bool {
    x as bool // ERROR cannot cast to bool
}
pub fn bad_ref(x: &u8) -> u32 {
    x as u32 // ERROR casting a reference is invalid
}
