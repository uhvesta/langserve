// expressions/method-call: the receiver's type must be known where the method is called.
pub fn bad() {
    let mut v = Vec::new(); // ERROR type annotations needed
    for x in &v {
        x.len();
    }
    v.push("s");
}
pub fn closure() {
    let f = |s| s.len(); // ERROR type annotations needed
    f("abc");
}
