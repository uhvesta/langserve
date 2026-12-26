// expressions/type-cast: an operand is not made the type it is cast to, unless it is a literal.
pub fn go() -> (u64, u64) {
    let i = 5;
    let j = i as u64;
    let _x = i;
//           ^ type: i32
    (j, 7 as u64)
}
pub fn bounds(f: impl Fn(u8) -> u16, g: &impl AsRef<str>) {
    let _x = f;
//           ^ type: impl Fn(u8) -> u16
    let _y = g;
//           ^ type: &impl AsRef<str>
}
