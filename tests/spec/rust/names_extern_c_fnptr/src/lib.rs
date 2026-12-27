pub fn take(cb: unsafe extern "C" fn(i32) -> i32) {
    let f = cb;
//      ^ type: unsafe extern "C" fn(i32) -> i32
    let _ = f;
}
