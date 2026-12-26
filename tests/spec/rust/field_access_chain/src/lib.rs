// expressions/field, tuple: fields auto-deref through references and boxes, tuple indices nest.
pub struct A {
    pub b: Box<B>,
}
pub struct B {
    pub t: (u8, (i16, char)),
}
pub fn go(a: &&A) {
    let x = a.b.t.0;
//      ^ type: u8
    let y = a.b.t.1 .1;
//      ^ type: char
    let z = a.b.t.1.0;
//      ^ type: i16
}
pub fn bad(a: A) {
    a.b.t.2; // ERROR no field on tuple
}
pub fn prim(x: u8) {
    x.a; // ERROR primitive type has no fields
}
