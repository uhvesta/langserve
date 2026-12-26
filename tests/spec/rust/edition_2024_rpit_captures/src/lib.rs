// types/impl-trait, 2024: a returned impl Trait captures the input lifetimes by default.
pub fn chars(s: &str) -> impl Iterator<Item = char> {
    s.chars()
}
pub fn none(s: &str) -> impl Copy + use<> {
    s.len()
}
pub fn ok() {
    let n;
    {
        let s = String::from("x");
        n = none(&s);
    }
    let m = n;
}
pub fn bad() {
    let it;
    {
        let s = String::from("x");
        it = chars(&s); // ERROR borrowed value does not live long enough
    }
    drop(it);
}
