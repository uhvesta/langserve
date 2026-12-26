// items/generics, traits: a trait's default type parameter is Self.
pub trait Merge<Rhs = Self> {
    fn merge(self, r: Rhs) -> Self;
}
impl Merge for u8 {
    fn merge(self, r: u8) -> u8 {
        self | r
    }
}
pub fn all<T: Merge + Copy>(a: T) -> T {
    a.merge(a)
}
pub fn go() {
    let v = all(1u8).merge(2);
//      ^ type: u8
}
pub fn bad() {
    all(1u16); // ERROR Merge is not implemented
}
