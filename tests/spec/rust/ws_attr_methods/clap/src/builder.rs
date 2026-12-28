pub struct Arg(pub u8);
pub struct Command;
impl Arg {
    pub fn long(self, _name: &str) -> Self {
        self
    }
    pub fn value_name(self, _name: &str) -> Self {
        self
    }
}
impl Command {
    pub fn long(self, _name: &str) -> Self {
        self
    }
}
