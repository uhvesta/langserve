// items/use-declarations: the same item reaching a module through two globs is not ambiguous.
pub mod origin {
    pub struct Shared(pub u8);
}
pub mod left {
    pub use crate::origin::*;
}
pub mod right {
    pub use crate::origin::Shared;
}
pub mod both {
    use crate::left::*;
    use crate::right::*;
    pub fn go() -> u8 {
        Shared(5).0
    }
}
