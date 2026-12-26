// names/scopes: a binding cannot shadow a const, static or unit struct in scope.
pub const LIMIT: u8 = 1;
pub static SEEN: u8 = 2;
pub struct Unit;
pub fn a() {
    let SEEN = 3u8; // ERROR let bindings cannot shadow statics
    let LIMIT = 1u8; // ERROR constant makes the pattern refutable
}
pub fn b(x: u8) {
    let Unit = x; // ERROR mismatched types
}
