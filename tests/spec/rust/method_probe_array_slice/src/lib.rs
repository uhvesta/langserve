// expressions/method-call: arrays unsize to slices last; by-value into_iter on arrays in 2021.
pub fn go(a: [String; 2], b: &[u8; 3]) {
    let n = b.len();
//      ^ type: usize
    let f = b.first();
//      ^ type: Option<&u8>
    let r = b.into_iter().next();
//      ^ type: Option<&u8>
    let v = a.into_iter().next();
//      ^ type: Option<String>
}
