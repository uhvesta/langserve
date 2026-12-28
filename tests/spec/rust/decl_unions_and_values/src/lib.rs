// items/unions: writing a field or taking its address is safe, reading it is not.
#[derive(Clone, Copy)]
pub struct Pair {
    pub x: u8,
    pub y: u8,
}
#[derive(Clone, Copy)]
pub union U {
    pub a: u32,
    pub p: Pair,
}
pub fn fine(u: &mut U) -> *const u32 {
    u.a = 1;
    u.p.x = 2;
    let at = &raw const u.a;
    let _ = std::ptr::addr_of!(u.a);
    let _ = unsafe { u.p.y };
    at
}
pub unsafe fn whole(u: U) -> u32 {
    unsafe { u.a }
}
pub fn read(u: &U) -> u8 {
    u.p.x // ERROR access to union field is unsafe
}
pub fn lend(u: &mut U) -> &mut u32 {
    &mut u.a // ERROR access to union field is unsafe
}
pub fn constant<const N: usize, T: Default>() -> (usize, T) {
    let _ = format!("{}", stringify!(T));
    (N, T::default())
}
pub fn parameter<const N: usize, T>() -> usize {
    let _ = T; // ERROR found type parameter
    N
}
pub fn jump(n: u8) -> u8 {
    'out: {
        'l: for i in 0..n {
            if i > 2 {
                continue 'l;
            }
            if i > 1 {
                break 'out;
            }
            continue 'out; // ERROR labeled block
        }
    }
    n
}
