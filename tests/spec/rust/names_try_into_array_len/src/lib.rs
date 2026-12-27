// types: expected array length propagates into slice.try_into().unwrap() (from regex).
pub fn read_u32(slice: &[u8]) -> u32 {
    let arr = slice[..4].try_into().unwrap();
//      ^ type: [u8; 4]
    u32::from_ne_bytes(arr)
}
