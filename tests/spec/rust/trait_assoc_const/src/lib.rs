// items/associated-items: associated constants with defaults, generic use and use in patterns.
pub trait Id {
    const ID: u8 = 1;
    const NAME: &'static str;
}
pub struct A;
impl Id for A {
    const NAME: &'static str = "a";
}
pub struct B;
impl Id for B {
    const ID: u8 = 2;
    const NAME: &'static str = "b";
}
pub fn id<T: Id>() -> u8 {
    T::ID
}
pub fn go(x: u8) -> u8 {
    let n = match x {
//      ^ type: &str
        A::ID => A::NAME,
        B::ID => B::NAME,
        _ => <A as Id>::NAME,
    };
    id::<A>() + id::<B>() + n.len() as u8
}
pub fn bad<T: Id>() -> [u8; 1] {
    let _ = [0u8; T::ID as usize]; // ERROR generic parameters may not be used in const operations
    [0]
}
