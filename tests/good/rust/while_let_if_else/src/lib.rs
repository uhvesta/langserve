pub fn add(rev: bool, bytes: &[u8]) -> u32 {
    let mut it = bytes.iter().copied();
    let mut n = 0;
    while let Some(b) = if rev { it.next_back() } else { it.next() } {
        n += b as u32;
    }
    n
}
