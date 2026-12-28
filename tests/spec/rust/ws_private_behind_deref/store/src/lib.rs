pub struct View {
    pub raw: u8,
}
pub struct Store {
    raw: View,
    own: u8,
}
impl std::ops::Deref for Store {
    type Target = View;
    fn deref(&self) -> &View {
        &self.raw
    }
}
pub fn store() -> Store {
    Store { raw: View { raw: 1 }, own: 2 }
}
pub fn own(s: &Store) -> u8 {
    s.own
}
