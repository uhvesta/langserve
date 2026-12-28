// patterns: alternatives bind the same names, and one pattern binds a name once.
pub const K: u8 = 1;
pub enum E {
    A(u8, u8),
    B { x: u8 },
    C,
}
use E::C;
pub fn go(e: E, t: (u8, u8)) -> u8 {
    match e {
        E::A(x, K) | E::B { x } => x,
        E::A(..) | C => 0,
    }
}
pub fn nested(t: (Option<u8>, Option<u8>)) -> u8 {
    let ((Some(a), _) | (None, Some(a))) = t else { return 0 };
    match t {
        (Some(x) | None, _) if false => 1, // ERROR not bound in all patterns
        (Some(y), Some(y)) => 2, // ERROR bound more than once
        (Some(n @ 1), _) | (_, Some(n)) => n + a,
        _ => 3,
    }
}
