// types/inferred: later uses fix earlier variables, through generics and nested calls.
use std::collections::HashMap;
fn wrap<T>(t: T) -> Vec<T> {
    vec![t]
}
pub fn go() {
    let mut a = None;
//          ^ type: Option<Vec<Vec<u8>>>
    let mut m = HashMap::new();
//          ^ type: HashMap<String, Vec<usize>>
    m.entry(String::from("k")).or_insert_with(Vec::new).push(0usize);
    a = Some(wrap(wrap(1)));
    let b: Option<Vec<Vec<u8>>> = a;
    let c = Default::default();
//      ^ type: u128
    let d: u128 = c;
    let parsed = "3".parse().map(|n: u8| n);
//      ^ type: Result<u8, ParseIntError>
}
