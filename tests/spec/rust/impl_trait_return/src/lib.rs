// types/impl-trait: a returned impl Trait hides the concrete type and must be one type.
pub fn evens() -> impl Iterator<Item = u32> {
    (0..10).filter(|n| n % 2 == 0)
}
pub fn go() -> u32 {
    let first = evens().next();
//      ^ type: Option<u32>
    let total: u32 = evens().map(|n| n + 1).sum();
    first.unwrap_or(0) + total
}
pub fn hidden() -> impl std::fmt::Display {
    1u8
}
pub fn bad() -> u8 {
    hidden() + 1 // ERROR cannot add to an opaque type
}
