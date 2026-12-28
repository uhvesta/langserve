// paths: a module, a braced struct or an alias of a tuple struct is no value, whatever shares its name otherwise.
pub mod both {
    pub fn f() {}
}
pub fn both() {}
pub struct Braced {}
#[allow(non_snake_case)]
pub fn Braced() -> u8 {
    1
}
pub struct Tuple(pub u8);
pub type Alias = Tuple;
pub struct Unit;
pub type UnitAlias = Unit;
pub fn go() {
    both();
    both::f();
    let _ = Braced();
    let _ = Tuple(1);
    let _ = Unit;
    let m = 1u8;
    let _ = m;
    let _: Alias = Tuple(2);
}
pub mod m {}
pub fn bad() {
    let _ = m; // ERROR expected value, found module
    let _ = Alias(1); // ERROR expected function, found type alias
    let _ = UnitAlias; // ERROR expected value, found type alias
}
