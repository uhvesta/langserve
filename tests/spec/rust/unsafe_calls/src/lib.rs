// unsafety: unsafe functions, raw pointers and mutable statics need an unsafe block.
pub unsafe fn danger() -> u8 {
    1
}
static mut COUNTER: u8 = 0;
pub fn ok(p: *const u8) -> u8 {
    let q = &raw const COUNTER;
    unsafe { danger() + *p + *q }
}
pub fn a() -> u8 {
    danger() // ERROR call to unsafe function
}
pub fn b(p: *const u8) -> u8 {
    *p // ERROR dereference of raw pointer
}
pub fn c() {
    COUNTER += 1; // ERROR use of mutable static
}
