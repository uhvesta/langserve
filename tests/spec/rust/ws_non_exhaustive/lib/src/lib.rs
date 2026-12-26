// attributes/type_system, non_exhaustive: inside the crate the type stays exhaustive.
#[non_exhaustive]
pub enum E {
    A,
    B,
}
#[non_exhaustive]
pub struct S {
    pub a: u8,
}
pub fn local(e: E) -> S {
    match e {
        E::A => S { a: 1 },
        E::B => S { a: 2 },
    }
}
