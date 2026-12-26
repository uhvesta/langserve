// expressions/range: each range form has its own type.
pub fn go(v: &[u8]) {
    let a = 1u8..2;
//      ^ type: Range<u8>
    let b = ..=3i16;
//      ^ type: RangeToInclusive<i16>
    let c = 'a'..;
//      ^ type: RangeFrom<char>
    let d = ..;
//      ^ type: RangeFull
    let e = &v[1..];
//      ^ type: &[u8]
}
pub fn bad() {
    let _ = 1u8..2u16; // ERROR mismatched types
}
