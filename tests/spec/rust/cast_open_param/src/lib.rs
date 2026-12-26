// expressions/cast: `n as u64` says nothing about the type of `n`.
pub fn pack(v: &[u8]) -> u64 {
    let both = |a, b| ((a as u64) << 32) | b as u64;
    let n = both(v.len(), v.len());
//      ^ type: u64
    n
}
