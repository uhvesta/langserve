// trait-bounds: a method's where clause constrains the impl parameter only for that method.
pub struct C<T>(pub T);
impl<T> C<T> {
    pub fn max(self, o: T) -> T
    where
        T: Ord,
    {
        std::cmp::max(self.0, o)
    }
    pub fn take(self) -> T {
        self.0
    }
}
pub fn go() -> f64 {
    let a = C(1u8).max(2);
//      ^ type: u8
    let b = C(2.0).take();
//      ^ type: f64
    b
}
pub fn bad() {
    C(1.0f64).max(2.0); // ERROR the trait bound is not satisfied
}
