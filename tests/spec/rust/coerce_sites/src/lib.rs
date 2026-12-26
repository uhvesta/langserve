// type-coercions: lets, arguments, fields, returns and assignments coerce; generics do not.
pub struct H<'a> {
    pub s: &'a [u8],
}
pub fn take(s: &str) -> usize {
    s.len()
}
pub fn same<T>(_: T, _: T) {}
pub fn go(owned: String, v: Vec<u8>, a: [u8; 2]) {
    let s: &str = &owned;
//      ^ type: &str
    let n = take(&owned);
    let h = H { s: &v };
    let mut t: &[u8] = &a;
    t = &v;
    let boxed: Box<[u8]> = Box::new(a);
//      ^ type: Box<[u8]>
}
pub fn bad(a: &[u8; 2], b: &[u8; 3]) {
    same(a, b); // ERROR mismatched types
}
