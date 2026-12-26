// items/implementations: a blanket impl reaches every type meeting its bound, including references.
pub trait Describe {
    fn describe(&self) -> usize;
}
impl<T: std::fmt::Display + ?Sized> Describe for T {
    fn describe(&self) -> usize {
        self.to_string().len()
    }
}
pub fn go() -> usize {
    let n = 5u8.describe();
//      ^ type: usize
    n + "s".describe() + (&&'c').describe()
}
pub struct NoDisplay;
pub fn bad() -> usize {
    NoDisplay.describe() // ERROR method not satisfied
}
