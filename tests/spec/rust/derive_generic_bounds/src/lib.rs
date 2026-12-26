// attributes/derive: a derive bounds each type parameter, so the impl applies only when they match.
#[derive(Clone, Default, PartialEq, Debug)]
pub struct W<T>(pub T);
pub struct Opaque;
pub fn ok() -> bool {
    let a: W<u8> = Default::default();
    let b = a.clone();
//      ^ type: W<u8>
    a == b
}
pub fn bad(a: W<Opaque>, b: W<Opaque>) -> bool {
    a == b // ERROR binary operation cannot be applied
}
pub fn bad_default() {
    let w: W<Opaque> = Default::default(); // ERROR Default is not satisfied
}
