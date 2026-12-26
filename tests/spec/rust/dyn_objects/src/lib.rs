// types/trait-object: trait objects dispatch, need associated types named, and unsize from Box.
pub trait Speak {
    type Vol: Copy;
    fn speak(&self) -> Self::Vol;
}
pub struct Dog;
impl Speak for Dog {
    type Vol = u8;
    fn speak(&self) -> u8 {
        11
    }
}
pub fn all(v: &[Box<dyn Speak<Vol = u8>>]) -> u32 {
    v.iter().map(|s| u32::from(s.speak())).sum()
}
pub fn go() -> u32 {
    let v: Vec<Box<dyn Speak<Vol = u8>>> = vec![Box::new(Dog), Box::new(Dog)];
    let one = v[0].speak();
//      ^ type: u8
    all(&v) + u32::from(one)
}
pub fn bad(_: &dyn Speak) {} // ERROR associated type must be specified
