extern "C" {
    pub fn c_hook(cb: unsafe extern "C" fn(i32) -> i32);
}

pub fn take(cb: unsafe extern "C" fn(i32) -> i32) {
    let f = cb;
//      ^ type: unsafe extern "C" fn(i32) -> i32
    let h = c_hook;
//      ^ type: unsafe extern "C" fn(unsafe extern "C" fn(i32) -> i32) {c_hook}
    let _ = (f, h);
}
