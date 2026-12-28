pub trait Mark {}
impl Mark for u8 {}
ext::mark!(Mark);
pub trait Tokens {
    fn next(&self) -> Option<&Self> {
        Some(self)
    }
}
impl<T: Mark + ?Sized> Tokens for T {}
