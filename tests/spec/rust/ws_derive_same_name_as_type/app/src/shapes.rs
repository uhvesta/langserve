mod derives {
    pub use ext::Show;
}
mod traits {
    pub trait Show {}
}
use derives::*;
use traits::Show;
#[derive(Show)]
pub struct A;
impl Show for A {}
