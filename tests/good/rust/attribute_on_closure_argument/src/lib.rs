pub fn sum(v: &[u32]) -> u32 {
    v.iter().fold(
        0,
        #[inline(always)]
        |acc, v| acc + v,
    )
}
