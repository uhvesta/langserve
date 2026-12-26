// paths: a variant is not a type; a variant through a type alias is a value and a pattern.
pub enum E {
    V(u8),
    W { a: u8 },
}
pub type F = E;
pub fn go(e: F) -> u8 {
    let v = F::V(1);
//      ^ type: E
    let w = F::W { a: 2 };
    match e {
        F::V(n) => n,
        F::W { a } => a,
    }
}
pub fn bad(v: E::V) {} // ERROR expected type, found variant
