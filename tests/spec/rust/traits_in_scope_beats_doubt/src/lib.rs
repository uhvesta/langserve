// types: in-scope trait method beats an out-of-scope trait method with a matching blanket impl.
mod h;

pub trait WriteExt {
    fn write_i8(&mut self, n: i8) -> u32 {
        n as u32
    }
}
impl<T> WriteExt for T {}

pub fn go(w: &mut h::Dummy) -> u32 {
    let r = w.write_i8(1);
//      ^ type: u32
    r
}
