// expressions/if, 2024 let chains: each binding is visible to the rest of the chain and the body.
pub fn go(a: Option<Option<u8>>, b: Result<u16, ()>) -> u16 {
    if let Some(inner) = a
        && let Some(n) = inner
        && n > 1
        && let Ok(m) = b
    {
        let t = (n, m);
//          ^ type: (u8, u16)
        u16::from(t.0) + t.1
    } else {
        0
    }
}
pub fn bad(a: Option<u8>) {
    if let Some(n) = a
        && n > 0
    {
    } else {
        let m = n; // ERROR cannot find value
    }
}
