// A derive macro and a type or trait of the same name live side by side.
mod inner;
mod shapes;
use ext::Error;
#[derive(Error)]
pub struct PipeError;
pub use PipeError as Error;
pub fn f() -> Result<u8, Error> {
    Err(PipeError)
}
