// types: coercing Box<?E> to Box<dyn Error> does not bind ?E to dyn Error, preserving TryFromIntError.
use std::error::Error;
pub enum E {
    Ser(Box<dyn Error + Send + Sync>),
}
fn take(_: i32) {}
pub fn go(n: usize) -> Result<(), E> {
    let x = n.try_into().map_err(|e| {
        let b = Box::new(e);
//          ^ type: Box<std::num::TryFromIntError>
        let _e2 = e;
//          ^ type: std::num::TryFromIntError
        E::Ser(b)
    })?;
    take(x);
    Ok(())
}
