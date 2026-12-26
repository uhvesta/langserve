// items/unions: reads are unsafe, writes are not, and fields must not need dropping.
pub union U {
    pub a: u32,
    pub b: f32,
}
pub fn ok() -> u32 {
    let mut u = U { a: 1 };
    u.b = 2.0;
    let v = unsafe { u.a };
//      ^ type: u32
    v
}
pub fn bad_read(u: U) -> f32 {
    u.b // ERROR access to union field is unsafe
}
pub fn bad_two() {
    let u = U { a: 1, b: 2.0 }; // ERROR union expressions should have exactly one field
}
pub union V {
    pub s: std::mem::ManuallyDrop<String>,
    pub n: u8,
}
