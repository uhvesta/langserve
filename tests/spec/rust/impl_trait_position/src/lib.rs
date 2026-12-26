// types/impl-trait: impl Trait is not allowed in a let type or a field.
pub struct S {
    pub f: impl Copy, // ERROR impl Trait not allowed here
}
pub fn go() {
    let x: impl Copy = 1; // ERROR impl Trait not allowed here
}
