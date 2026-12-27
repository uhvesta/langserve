// macros: #[macro_use] mod crate_root; crate_root!(); (from serde_core!).
#[macro_use]
mod crate_root;

crate_root!();

pub fn call() -> i32 {
    let x = value();
    //  ^ type: i32
    x
}
