#[macro_use]
mod macros;
pub struct Arg(pub u8);
impl Arg {
    pub fn get(&self) -> u8 {
        self.0
    }
}
fn kept() {}
pub fn go() -> Arg {
    kept();
    arg!(1)
}
