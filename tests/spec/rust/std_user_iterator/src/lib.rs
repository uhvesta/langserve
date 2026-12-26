// items/traits: implementing Iterator gives every adapter, typed by the Item associated type.
pub struct Count(pub u16);
impl Iterator for Count {
    type Item = u16;
    fn next(&mut self) -> Option<Self::Item> {
        self.0 = self.0.checked_sub(1)?;
        Some(self.0)
    }
}
pub fn go() {
    let v = Count(3).map(|x| (x, x > 1)).collect::<Vec<_>>();
//      ^ type: Vec<(u16, bool)>
    let m = Count(3).max();
//      ^ type: Option<u16>
    for x in Count(2).skip(1) {
        let y = x;
//          ^ type: u16
    }
}
pub fn bad() -> Vec<u8> {
    Count(1).collect() // ERROR cannot be built from an iterator over u16
}
