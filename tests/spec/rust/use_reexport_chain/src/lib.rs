// items/use-declarations: a chain of renamed re-exports, including an enum's variants.
pub mod deep {
    pub mod deeper {
        pub enum Color {
            Red,
            Green(u8),
        }
    }
    pub use deeper::Color as Hue;
}
pub mod api {
    pub use super::deep::Hue::{self, *};
}
use api::*;
pub fn go(h: Hue) -> u8 {
    let g = Green(3);
//      ^ type: Color
    match h {
        Red => 0,
        Green(n) => n,
    }
}
