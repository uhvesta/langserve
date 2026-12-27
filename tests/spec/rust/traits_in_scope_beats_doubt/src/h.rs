pub trait Hasher {
    fn write_i8(&mut self, i: i8);
}
pub struct Dummy;
impl Hasher for Dummy {
    fn write_i8(&mut self, _i: i8) {}
}
impl<H: Hasher + ?Sized> Hasher for &mut H {
    fn write_i8(&mut self, i: i8) {
        (**self).write_i8(i);
    }
}
