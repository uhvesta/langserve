// patterns, slice patterns: fixed, prefix, suffix and rest bindings on slices and arrays.
pub fn go(s: &[u8], a: [i16; 4]) {
    match s {
        [] => {}
        [one] => {
            let o = one;
//              ^ type: &u8
        }
        [first, rest @ .., last] => {
            let r = rest;
//              ^ type: &[u8]
        }
    }
    let [h, mid @ .., _] = a;
//       ^ type: i16
//          ^ type: [i16; 2]
}
