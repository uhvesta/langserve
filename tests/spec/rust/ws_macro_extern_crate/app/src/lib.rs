// Which crate a name stands for, when a macro writes the `extern crate`.
stdx::tree_crates! {
    extern crate low or ra_ap_low;
}
stdx::select_crates! {
    extern crate deep or ra_ap_deep;
}
pub mod inner;
pub fn go() -> u8 {
    let p = low::parse();
//               ^ def: ../../ra_ap_low/src/lib.rs:2
    let _ = deep::parse();
//                ^ def: ../../ra_ap_deep/src/lib.rs:2
    p.0
}
