// names/scopes, higher-ranked bounds: a for<'a> lifetime lets a closure take any borrow.
pub fn each<F>(f: F) -> usize
where
    F: for<'a> Fn(&'a str) -> &'a str,
{
    let s = String::from("ab");
    f(&s).len()
}
pub fn first<'x>(s: &'x str) -> &'x str {
    s
}
pub struct Keep<'k>(pub &'k str);
pub fn go() -> usize {
    let k: for<'a> fn(&'a str) -> &'a str = first;
    let n = each(k) + each(|s| &s[..1]);
//      ^ type: usize
    n
}
pub fn bad() -> usize {
    let s = String::from("x");
    let kept = Keep(&s); // ERROR does not live long enough
    each(move |_| kept.0)
}
