// visibility-and-privacy: a private field may not be named in a pattern, a literal or an update.
pub mod m {
    #[derive(Default)]
    pub struct S {
        pub a: u8,
        b: u8,
    }
}
pub fn rest(s: m::S) -> u8 {
    let m::S { a, .. } = s;
    a
}
pub fn pattern(s: m::S) {
    let m::S { a: _, b: _ } = s; // ERROR private field
}
pub fn literal() -> m::S {
    m::S { a: 1, b: 2 } // ERROR private field
}
