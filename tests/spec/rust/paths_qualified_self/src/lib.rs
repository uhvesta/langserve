// paths: <T as Trait>::item and <T>::item in type and value position.
pub trait Shape {
    type Unit: Default;
    const SIDES: u8;
    fn name() -> &'static str;
}
pub struct Sq;
impl Shape for Sq {
    type Unit = i16;
    const SIDES: u8 = 4;
    fn name() -> &'static str {
        "sq"
    }
}
impl Sq {
    pub const SIDES: u32 = 40;
    pub fn name() -> usize {
        9
    }
}
pub fn go() {
    let u: <Sq as Shape>::Unit = Default::default();
//      ^ type: i16
    let a = Sq::SIDES;
//      ^ type: u32
    let b = <Sq as Shape>::SIDES;
//      ^ type: u8
    let c = <Sq>::name();
//      ^ type: usize
    let d = <Sq as Shape>::name();
//      ^ type: &str
}
