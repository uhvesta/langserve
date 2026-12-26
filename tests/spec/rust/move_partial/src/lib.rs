// ownership: moving one field leaves the others usable but not the whole.
pub struct P {
    pub a: String,
    pub b: String,
    pub c: u8,
}
pub fn ok(p: P) -> u8 {
    let a = p.a;
    let b = p.b;
    p.c
}
pub fn bad(p: P) {
    let a = p.a;
    let whole = p; // ERROR use of partially moved value
}
pub fn pattern(p: P) {
    let P { a, .. } = p;
    let n = p.b.len();
    let m = p.a.len(); // ERROR borrow of moved value
}
