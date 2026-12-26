// trait-object lifetime defaults: Box<dyn Tr> is 'static unless said otherwise.
pub trait T {}
impl T for &u8 {}
pub fn ok<'a>(x: &'a u8) -> Box<dyn T + 'a> {
    Box::new(x)
}
pub fn bad<'a>(x: &'a u8) -> Box<dyn T> {
    Box::new(x) // ERROR lifetime may not live long enough
}
