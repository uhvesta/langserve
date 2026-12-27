// gap: fn-item generic arg inference for `Ok`/`ptr::null_mut` and FFI alias resolution (`c_int`/`c_char`, as in `diesel` and `tokio`).
use core::ffi::{c_char, c_int};

pub fn ffi_try(len: usize) -> Option<i32> {
    let Ok(size) = c_int::try_from(len + 1) else {
//         ^ type: i32
        return None;
    };
    let _p: *const c_char = std::ptr::null();
//                 ^ type: i8
    let _q: *mut core::ffi::c_void = std::ptr::null_mut();
    Some(size)
}

pub fn ok_item() -> Result<(), std::io::Error> {
    Ok(())
//  ^ type: fn(()) -> Result<(), Error> {Ok}
}
