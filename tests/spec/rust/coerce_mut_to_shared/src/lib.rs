// type-coercions: &mut T becomes &T but not the reverse, also through Deref.
pub fn read(v: &[u8]) -> usize {
    v.len()
}
pub fn write(v: &mut [u8]) {
    v[0] = 1;
}
pub fn go(v: &mut Vec<u8>) -> usize {
    write(v);
    read(v)
}
pub fn bad(v: &Vec<u8>) {
    write(v); // ERROR mismatched types
}
