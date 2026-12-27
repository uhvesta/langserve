// types: const expressions in array lengths evaluate to concrete sizes (`10240`, `16`, `9`, `20`).
pub struct Sz;

impl Sz {
    pub const N: usize = 4;
}

pub fn f() -> (&'static [u8; 1024 * 10], [u8; 1 << 4], [u8; Sz::N * 2 + 1], [u8; (2 + 3) * 4]) {
    let a = &[b'x'; 1024 * 10];
//      ^ type: &[u8; 10240]
    let b = [0u8; 1 << 4];
//      ^ type: [u8; 16]
    let c = [0u8; Sz::N * 2 + 1];
//      ^ type: [u8; 9]
    let d = [0u8; (2 + 3) * 4];
//      ^ type: [u8; 20]
    (a, b, c, d)
}
