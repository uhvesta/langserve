// items/traits: associated functions without self are called through the type that implements them.
pub trait Zero {
    fn zero() -> Self;
    fn twice() -> (Self, Self)
    where
        Self: Sized,
    {
        (Self::zero(), Self::zero())
    }
}
impl Zero for u8 {
    fn zero() -> u8 {
        0
    }
}
impl Zero for String {
    fn zero() -> Self {
        String::new()
    }
}
pub fn make<T: Zero>() -> T {
    T::zero()
}
pub fn go() {
    let a: u8 = Zero::zero();
    let b = <String as Zero>::zero();
//      ^ type: String
    let c = u8::twice();
//      ^ type: (u8, u8)
    let d = make::<String>();
//      ^ type: String
}
pub fn bad() {
    let x = Zero::zero(); // ERROR type annotations needed
}
