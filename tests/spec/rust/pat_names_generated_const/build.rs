fn main() {
    let out = std::path::Path::new(&std::env::var("OUT_DIR").unwrap()).join("bindings.rs");
    std::fs::write(out, "pub const LOW: u32 = 1; pub const HIGH: u32 = 2; pub enum Kind { One, Two }").unwrap();
}
