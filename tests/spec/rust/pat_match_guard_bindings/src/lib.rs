// patterns, match guards: bindings are visible in the guard and arm, and @ keeps both.
pub fn go(v: Option<(u8, String)>) -> usize {
    match v {
        Some((n, ref s)) if s.len() > usize::from(n) => s.len(),
        Some(ref whole @ (n, _)) if n > 0 => {
            let w = whole;
//              ^ type: &(u8, String)
            w.1.len()
        }
        Some((_, s)) => s.len(),
        None => 0,
    }
}
