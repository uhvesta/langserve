// expressions/loop, for: the pattern takes IntoIterator's item, by value or by reference.
pub fn go(mut v: Vec<String>, m: std::collections::BTreeMap<u8, i16>) {
    for s in &v {
        let a = s;
//          ^ type: &String
    }
    for s in &mut v {
        let b = s;
//          ^ type: &mut String
    }
    for (k, val) in &m {
        let c = (k, val);
//          ^ type: (&u8, &i16)
    }
    for (i, ch) in "ab".char_indices().rev() {
        let d = (i, ch);
//          ^ type: (usize, char)
    }
    for s in v {
        let e = s;
//          ^ type: String
    }
}
pub fn bad() {
    for x in 5u8 {} // ERROR u8 is not an iterator
}
