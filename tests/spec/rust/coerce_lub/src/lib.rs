// type-coercions, LUB: branches agree on a common type, first branch setting the target.
pub fn f1() -> u8 {
    1
}
pub fn f2() -> u8 {
    2
}
pub fn go(flag: bool, s: &String, t: &str) {
    let a = if flag { f1 } else { f2 };
//      ^ type: fn() -> u8
    let b = [|x: u8| x, |x: u8| x + 1];
    let c = b[0];
    let d = if flag { t } else { s };
//      ^ type: &str
    let arr = [&[1u8, 2][..], &[3]];
//      ^ type: [&[u8]; 2]
}
pub fn bad(a: &[u8; 1], b: &[u8; 2], flag: bool) {
    let x = if flag { 1u8 } else { 2u16 }; // ERROR mismatched types
}
