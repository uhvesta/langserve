// A field that is not visible is passed over for one of what the value leads to.
pub fn f() -> u8 {
    let s = store::store();
    let r: u8 = s.raw;
    r
}
pub fn g() -> u8 {
    store::store().own // ERROR private, and nothing behind it has one
}
