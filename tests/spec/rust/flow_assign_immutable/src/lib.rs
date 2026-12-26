// variables: immutable bindings and shared references cannot be written.
pub struct P {
    pub a: u8,
}
pub fn a(p: P) {
    p.a = 1; // ERROR cannot assign to field of immutable binding
}
pub fn b(p: &P) {
    p.a = 1; // ERROR cannot assign through a shared reference
}
pub fn c(x: u8) {
    x += 1; // ERROR cannot assign twice to immutable variable
}
pub fn d(v: &[u8]) {
    v[0] = 1; // ERROR cannot assign to data in a shared reference
}
pub fn e(p: &mut P, q: u8) {
    p.a = q;
    let mut own = P { a: 0 };
    own.a += p.a;
}
