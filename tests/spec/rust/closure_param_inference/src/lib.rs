// expressions/closure: parameter types come from the expected bound, else from the first call.
pub fn apply<T, U>(t: T, f: impl FnOnce(T) -> U) -> U {
    f(t)
}
pub struct W {
    pub v: u8,
}
pub fn go() {
    let a = apply(W { v: 1 }, |w| w.v);
//      ^ type: u8
    let b = apply("s", |s| (s.len(), s));
//      ^ type: (usize, &str)
    let id = |x| x;
    let c = id(5u16);
//      ^ type: u16
    let ann = |x: &str| -> usize { x.len() };
    let d = ann(&String::new());
//      ^ type: usize
}
pub fn bad() {
    let id = |x| x;
    id(1u8);
    id("s"); // ERROR mismatched types
}
