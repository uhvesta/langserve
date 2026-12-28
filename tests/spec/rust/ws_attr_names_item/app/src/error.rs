#[ext::ext(name=NumExt)]
pub impl u8 {
    fn twice(&self) -> u8 {
        2 * *self
    }
}
