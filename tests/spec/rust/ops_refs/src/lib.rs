// expressions/operator: a reference operand needs its own impl; primitives have them.
pub fn go(a: &u8, b: &u8) {
    let c = a + b;
//      ^ type: u8
    let d = *a + b;
//      ^ type: u8
    let e = a == b;
//      ^ type: bool
    let f = -&1.5f32;
//      ^ type: f32
}
pub struct N;
impl std::ops::Add for N {
    type Output = N;
    fn add(self, _: N) -> N {
        N
    }
}
pub fn bad(a: &N, b: &N) {
    a + b; // ERROR cannot add reference to reference
}
pub fn mixed(a: &u8, b: u8) -> bool {
    a == b // ERROR cannot compare reference with value
}
