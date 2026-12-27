// names: `#[macro_export]` macro in a submodule resolves via `use crate::my_export;`.
pub mod macros;

pub mod user {
    use crate::my_export;
//             ^ def: macros.rs:2

    pub fn go() -> i32 {
        my_export!(1)
    }
}
