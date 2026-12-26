// items/associated-items: every item without a default is required, and bounds on it are checked.
pub trait T {
    type A: Copy;
    const C: u8;
    fn f();
}
pub struct S1;
impl T for S1 { // ERROR missing trait items
    type A = u8;
}
pub struct S2;
impl T for S2 {
    type A = String; // ERROR String is not Copy
    const C: u8 = 1;
    fn f() {}
    fn g() {} // ERROR not a member of the trait
}
pub struct S3;
impl T for S3 {
    type A = u8;
    const C: u16 = 1; // ERROR incompatible type for the constant
    fn f(x: u8) {} // ERROR incompatible signature
}
