// types: associated type bound `TryInto<u8, Error: Display>` in generic bound resolves `Result<u8, TryFromIntError>`.
use core::num::TryFromIntError;

pub fn conv<T: TryInto<u8, Error: core::fmt::Display>>(x: T) -> Result<u8, T::Error> {
    x.try_into()
}

pub fn go() -> Result<u8, TryFromIntError> {
    let r = conv(1i128);
//      ^ type: Result<u8, TryFromIntError>
    r
}
