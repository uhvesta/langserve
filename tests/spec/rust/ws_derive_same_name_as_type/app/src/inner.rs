use super::Error;
pub fn g() -> Result<u8, Error> {
    super::f()
}
pub fn h() -> Result<u8, Eror> { // ERROR cannot find type
    super::f()
}
