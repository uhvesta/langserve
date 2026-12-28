// The library's less common modules: names that a short description of it leaves out are still there.
// target: linux
#![cfg(unix)]
#![allow(dead_code)]
use std::os::linux::fs::MetadataExt as _;
use std::os::unix::thread::JoinHandleExt as _;
pub fn from_raw(signum: std::os::raw::c_int) -> std::os::raw::c_int {
    let n: std::os::raw::c_int = signum;
    n
}
pub fn owner(id: std::os::unix::raw::uid_t) -> bool {
    id == 0
}
