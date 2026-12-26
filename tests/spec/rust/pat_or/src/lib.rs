// patterns, or-patterns: every alternative binds the same names with the same type and mode.
pub enum E {
    A(u8, u8),
    B(u8),
    C { v: u8 },
}
pub fn go(e: E) -> u8 {
    match e {
        E::A(x, 0) | E::A(0, x) | E::B(x @ 1..=9) | E::C { v: x } => x,
        E::A(..) | E::B(_) => 0,
    }
}
pub fn nested(o: Option<(u8, Result<u8, u8>)>) -> u8 {
    let Some((n, Ok(m) | Err(m))) = o else { return 0 };
    n + m
}
