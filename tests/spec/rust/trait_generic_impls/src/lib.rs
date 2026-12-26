// trait resolution: one generic trait implemented twice is chosen by argument or expected type.
pub trait Conv<T> {
    fn conv(&self) -> T;
}
pub struct V;
impl Conv<u8> for V {
    fn conv(&self) -> u8 {
        1
    }
}
impl Conv<String> for V {
    fn conv(&self) -> String {
        "v".into()
    }
}
pub fn go() {
    let a: u8 = V.conv();
    let b = <V as Conv<String>>::conv(&V);
//      ^ type: String
    let c = Conv::<u8>::conv(&V);
//      ^ type: u8
}
pub fn bad() {
    let x = V.conv(); // ERROR type annotations needed
}
