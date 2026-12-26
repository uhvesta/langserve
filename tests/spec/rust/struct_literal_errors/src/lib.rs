// expressions/struct: each field once, all fields, and only existing ones.
pub struct S {
    pub a: u8,
    pub b: u8,
}
pub fn a() -> S {
    S { a: 1 } // ERROR missing field
}
pub fn b() -> S {
    S { a: 1, b: 2, c: 3 } // ERROR no field
}
pub fn c() -> S {
    S { a: 1, a: 2, b: 3 } // ERROR field specified more than once
}
pub fn d(a: u8) -> S {
    let b = 0u16;
    S { a, b } // ERROR mismatched types
}
pub fn e(s: S) -> u8 {
    s.z // ERROR no field
}
