pub fn two() -> u16 { 2 }
#[cfg(feature = "gone")]
pub fn odd() -> u16 { not_kept::here() }
