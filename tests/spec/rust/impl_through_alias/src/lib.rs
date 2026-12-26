// items/implementations: a trait implemented under the name an import gives it.
use std::error::Error as StdError;
use std::{fmt, io};
#[derive(Debug)]
pub struct Bad;
impl fmt::Display for Bad { fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str("bad") } }
impl StdError for Bad {}
pub fn wrap() -> io::Error {
    let e = io::Error::new(io::ErrorKind::InvalidInput, Bad);
//      ^ type: Error
    e
}
