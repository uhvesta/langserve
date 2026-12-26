// type-coercions: arguments are never auto-borrowed or auto-dereferenced by value.
pub fn by_ref(_: &u8) {}
pub fn by_val(_: u8) {}
pub fn go(x: u8, r: &u8) {
    by_ref(r);
    by_val(*r);
    by_ref(&x);
}
pub fn bad_ref(x: u8) {
    by_ref(x); // ERROR mismatched types
}
pub fn bad_val(r: &u8) {
    by_val(r); // ERROR mismatched types
}
