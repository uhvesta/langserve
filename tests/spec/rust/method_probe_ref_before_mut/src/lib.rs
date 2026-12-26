// expressions/method-call: a &self trait method is found before a &mut self inherent method.
pub struct F;
pub trait Bar {
    fn bar(&self) -> u32;
}
impl F {
    pub fn bar(&mut self) -> u64 {
        1
    }
}
impl Bar for F {
    fn bar(&self) -> u32 {
        2
    }
}
pub fn go() {
    let mut f = F;
    let a = f.bar();
//      ^ type: u32
    let m = &mut f;
    let b = m.bar();
//      ^ type: u64
}
