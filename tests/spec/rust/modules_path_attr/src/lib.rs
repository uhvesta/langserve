// items/modules: the path attribute names the file of a module.
#[path = "other_name.rs"]
mod real;
pub fn go() -> u8 {
    let v = real::value();
//      ^ type: u8
//                ^ def: other_name.rs:2
    v
}
