// trait resolution, core blanket impls: From gives Into, and TryFrom gives TryInto with its error.
use std::convert::TryFrom;
pub struct Even(pub u8);
impl TryFrom<u8> for Even {
    type Error = &'static str;
    fn try_from(v: u8) -> Result<Self, Self::Error> {
        if v % 2 == 0 {
            Ok(Even(v))
        } else {
            Err("odd")
        }
    }
}
impl From<Even> for u32 {
    fn from(e: Even) -> u32 {
        e.0.into()
    }
}
pub fn go() {
    let r: Result<Even, _> = 3u8.try_into();
    let e = Even::try_from(2);
//      ^ type: Result<Even, &str>
    let n: u32 = Even(4).into();
    let m = u32::from(Even(4));
//      ^ type: u32
}
pub fn bad(x: u32) -> u8 {
    u8::from(x) // ERROR From is not implemented
}
