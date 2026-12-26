// types/closure, lifetime elision: a closure's inferred return does not borrow from its argument.
pub fn go() -> usize {
    fn id(s: &str) -> &str {
        s
    }
    let ok = id;
    let bad = |s: &str| s; // ERROR lifetime may not live long enough
    ok("a").len() + bad("b").len()
}
