// patterns, binding modes: a non-reference pattern against a reference binds by reference.
pub struct P {
    pub a: u8,
    pub b: String,
}
pub fn go(p: &P, q: &mut (u8, Option<i8>), r: &&Option<u16>) {
    let P { a, b } = p;
//          ^ type: &u8
//             ^ type: &String
    let (x, Some(y)) = q else { return };
//       ^ type: &mut u8
//               ^ type: &mut i8
    if let Some(z) = r {
        let z2 = z;
//          ^ type: &u16
    }
    let &P { a: c, .. } = p;
//              ^ type: u8
}
