// types/closure: a closure that moves a capture out is only FnOnce.
pub fn need_fn(f: impl Fn() -> String) -> String {
    f()
}
pub fn bad(s: String) -> String {
    need_fn(move || s) // ERROR cannot move out of an Fn closure
}
pub fn twice(s: String) {
    let f = move || s;
    let a = f();
    let b = f(); // ERROR use of moved value
}
