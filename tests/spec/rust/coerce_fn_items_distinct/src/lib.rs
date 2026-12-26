// types/function-item: every function item has its own type.
pub fn a() {}
pub fn b() {}
pub fn go() {
    let mut f = a;
    f = b; // ERROR mismatched types
}
pub fn fine() {
    let mut g: fn() = a;
    g = b;
    g();
}
