// types/impl-trait: impl Trait in argument position is an anonymous parameter without turbofish.
pub fn takes(x: impl Into<u64>) -> u64 {
    x.into()
}
pub fn go() -> u64 {
    takes(1u8) + takes(2u32)
}
pub fn bad() -> u64 {
    takes::<u8>(1) // ERROR cannot provide explicit generic arguments
}
