// const_eval: const fns, loops in const, array lengths and discriminants.
pub const fn fib(n: u8) -> usize {
    let (mut a, mut b, mut i) = (0, 1, 0);
    while i < n {
        (a, b) = (b, a + b);
        i += 1;
    }
    a
}
pub const LEN: usize = fib(6);
pub static TABLE: [u8; LEN] = [0; fib(6)];
pub enum E {
    A = LEN as isize,
    B,
}
pub fn go() {
    let a = [0u8; fib(3)];
//      ^ type: [u8; 2]
    let b = const { fib(4) * 2 };
//      ^ type: usize
    let c: [u8; 8] = TABLE;
}
