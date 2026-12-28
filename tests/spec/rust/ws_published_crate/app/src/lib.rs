// A dependency by version alone is the published crate, also when the workspace has one of that name.
pub fn go() -> thing::Published {
    let a: char = thing::make();
    let b: u8 = thing::make(); // ERROR the published one gives a char
    let _ = (a, b);
    thing::Published
}
pub fn own() -> thing::Own { // ERROR only the workspace's has it
    loop {}
}
