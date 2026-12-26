// items/modules: a module declaration without a file is an error.
pub mod present {
    pub struct S;
}
mod absent; // ERROR file not found for module
pub fn go() -> present::S {
    present::S
}
