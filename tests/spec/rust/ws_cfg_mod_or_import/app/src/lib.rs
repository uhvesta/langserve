// `imp` is a module of the crate without `std`, and `std::io` with it.
mod io;
pub struct Bad;
impl From<Bad> for io::Error {
    fn from(_: Bad) -> Self {
        io::Error::from(io::ErrorKind::Other)
    }
}
pub fn go() -> std::io::Result<()> {
    Err(Bad)?;
    Ok(())
}
pub fn kind(e: io::Error) -> u8 {
    let k = e.kind();
    k // ERROR a kind is no number
}
