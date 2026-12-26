// paths: T::Item is ambiguous when two bounds declare it, and needs the qualified form.
pub trait A {
    type Item;
}
pub trait B {
    type Item;
}
pub fn ok<T: A + B>(x: <T as A>::Item) -> <T as A>::Item {
    x
}
pub fn bad<T: A + B>(x: T::Item) {} // ERROR ambiguous associated type
