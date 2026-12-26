// expressions/field, method-call: a field and a method may share a name; a closure field needs parens.
pub struct S {
    pub len: u16,
    pub op: fn(u8) -> i64,
}
impl S {
    pub fn len(&self) -> u32 {
        3
    }
}
pub fn go(s: S) {
    let a = s.len;
//      ^ type: u16
    let b = s.len();
//      ^ type: u32
    let c = (s.op)(1);
//      ^ type: i64
}
pub fn bad(s: S) {
    s.op(1); // ERROR no method found
}
