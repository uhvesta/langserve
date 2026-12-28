// identifiers: a member called r#match, r#if or r#for is no keyword where it is read.
pub enum Kind {
    Exact(String),
    Contains(String),
}
pub struct Header {
    pub r#match: Kind,
    pub r#if: Option<u8>,
    pub r#for: [u8; 2],
}
pub fn go(h: &Header, v: &str) -> bool {
    let hit = match &h.r#match {
        Kind::Exact(exact) => v == exact,
        Kind::Contains(contains) => {
            if v.is_empty() {
                false
            } else {
                v.contains(contains.as_str())
            }
        }
    };
    if let Some(n) = h.r#if {
        return n > 1;
    }
    for x in h.r#for {
        if x > 0 {
            return hit;
        }
    }
    match h.r#if {
        Some(m) if m > 2 => exact(m), // ERROR not found in this scope
        _ => hit,
    }
}
