// names/scopes: a method may not redeclare a generic parameter of its impl or trait.
pub trait Tr<T> {
    fn m<T>(); // ERROR name already used
}
pub struct S<U>(U);
impl<U> S<U> {
    pub fn ok<V>(v: V) -> V {
        v
    }
    pub fn bad<U>() {} // ERROR name already used
}
