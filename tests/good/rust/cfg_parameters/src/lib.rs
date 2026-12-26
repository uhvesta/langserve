pub struct R;
fn unary(_: &R, #[cfg(feature = "full")] allow: bool, n: u32) -> u32 {
    #[cfg(feature = "full")]
    { if allow { return 2; } }
    n
}
#[cfg(not(feature = "full"))]
pub fn f() -> u32 { unary(&R, 1) }
