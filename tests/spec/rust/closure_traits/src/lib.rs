// types/closure: what a closure does with its captures decides Fn, FnMut or FnOnce.
pub fn call(f: impl Fn() -> usize) -> usize {
    f()
}
pub fn call_mut(mut f: impl FnMut()) {
    f();
}
pub fn call_once(f: impl FnOnce() -> String) -> String {
    f()
}
pub fn go(s: String) {
    let n = call(|| s.len());
//      ^ type: usize
    let mut k = 0u8;
    call_mut(|| k += 1);
    let t = call_once(move || s);
//      ^ type: String
}
pub fn bad_fn(s: String) {
    let mut k = 0;
    call(|| {
        k += 1; // ERROR cannot assign to captured variable in an Fn closure
        k
    });
}
