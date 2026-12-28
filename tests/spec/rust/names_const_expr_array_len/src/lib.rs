// types: const expressions in array lengths evaluate to concrete sizes (`10240`, `16`, `9`, `20`), and so does `NAME.len()` of a string, bytes or an array.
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

const MSG: &[u8] = b"Hello, world!";
const NAME: &str = "abc";
const LIST: [u16; 3] = [1, 2, 3];
const REQUEST: &[u8] = &[1; 64];

pub fn lengths() -> usize {
    const BOTH: usize = MSG.len() + NAME.len();
    let e = [0u8; MSG.len()];
//      ^ type: [u8; 13]
    let g = [0u8; BOTH];
//      ^ type: [u8; 16]
    let h = [0u8; LIST.len()];
//      ^ type: [u8; 3]
    let i = [0u8; REQUEST.len()];
//      ^ type: [u8; 64]
    e.len() + g.len() + h.len() + i.len()
}
