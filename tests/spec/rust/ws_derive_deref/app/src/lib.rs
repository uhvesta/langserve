// The field is of what the derived `Deref` leads to, the method of the wrapper itself.
use mk::Deref;
pub struct Top {
    pub context: u8,
}
#[derive(Deref)]
pub struct Nested(Top);
impl Nested {
    pub fn context(&self) -> u8 {
        self.context
    }
}
pub struct Plain;
impl Plain {
    pub fn context(&self) -> u8 {
        self.context // ERROR a method, no field
    }
}
