// types: a C function that takes any number of arguments is shown with its `...` (from tokio's `fcntl`).
use std::ffi::{c_char, c_int};

extern "C" {
    pub fn printf(format: *const c_char, ...) -> c_int;
}

pub fn f() -> c_int {
    let call = printf;
//      ^ type: unsafe extern "C" fn(*const i8, ...) -> i32 {printf}
    unsafe { call(c"%d".as_ptr(), 1 as c_int) }
}
