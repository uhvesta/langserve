// items/generics: the number of generic arguments must fit the parameters.
pub struct P<A, B = u8>(pub A, pub B);
pub fn a(_: P<u8>, _: P<u8, u8>) {}
pub fn b(_: P<u8, u8, u8>) {} // ERROR too many generic arguments
pub fn c(_: P) {} // ERROR missing generics
pub fn id<T>(t: T) -> T {
    t
}
pub fn d() {
    let _ = id::<u8, u8>(1); // ERROR too many generic arguments
}
