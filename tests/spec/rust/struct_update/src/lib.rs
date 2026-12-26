// expressions/struct: update syntax fills the rest; FRU may change no field types without generics.
#[derive(Clone, Default)]
pub struct C {
    pub a: u8,
    pub b: String,
    pub c: i16,
}
pub fn go(base: C) {
    let x = C { a: 1, ..base.clone() };
//      ^ type: C
    let y = C {
        b: String::new(),
        ..Default::default()
    };
    let z = C { ..base };
}
pub fn bad(base: C) {
    let x = C { a: 1, ..0 }; // ERROR mismatched types
}
