extern "C" {
    pub fn c_hook(cb: unsafe extern "C" fn(i32) -> i32);
}

extern "C" fn trampoline(x: i32) -> i32 { x }

pub fn take(cb: unsafe extern "C" fn(i32) -> i32) {
    let f = cb;
//      ^ type: unsafe extern "C" fn(i32) -> i32
    let h = c_hook;
//      ^ type: unsafe extern "C" fn(unsafe extern "C" fn(i32) -> i32) {c_hook}
    let p: extern "C" fn(i32) -> i32 = trampoline;
    let _ = (f, h, p);
}
