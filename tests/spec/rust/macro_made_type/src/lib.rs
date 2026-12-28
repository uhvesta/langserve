// `define! { pub struct X; }` reads like a struct, but the type is what the macro makes of it: a value
// `X` is of that type, and a variant `V` may have become `V(V)`.
#[macro_use]
mod macros;
pub mod rejection;
use rejection::*;

#[derive(Debug)]
pub struct Error(pub String);

pub fn a() -> Result<u8, Rejection> {
    let m = Missing;
//      ^ type: Missing
    let v = Rejection::Missing(Missing);
//      ^ type: Rejection
    if m.status() == 1 {
        return Err(m.into());
    }
    match v {
        Rejection::Data(d) => {
//                      ^ type: Data
            Err(d.into())
        }
        Rejection::Missing(d) => {
//                         ^ type: Missing
            let e: Rejection = d.into();
            Err(e)
        }
    }
}
pub fn b() {
    let _: u8 = Missing; // ERROR
}
pub fn c() {
    let _: Rejection = Rejection::Missing; // ERROR
}
