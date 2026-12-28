// use-declarations: of two items of one name in modules that are both globbed, only the public one counts.
pub mod ops {
    #[derive(Default)]
    pub struct Command {
        pub name: u8,
    }
}
mod state {
    pub mod cli {
        pub struct Command {
            named: u8,
        }
        fn too_large() -> u8 {
            Command { named: 1 }.named
        }
        pub fn cli() -> u8 {
            too_large()
        }
    }
    pub mod other {
        pub fn too_large(n: usize) -> usize {
            n
        }
        fn digest(a: u8) -> u8 {
            a
        }
        pub fn other() -> u8 {
            digest(1)
        }
    }
    pub use cli::cli;
    pub use cli::*;
    pub use other::*;
    pub mod user {
        use super::*;
        use crate::ops::Command;
        pub fn go() -> Command {
            let _ = crate::state::too_large(2) + too_large(3);
            Command { name: 1 }
        }
        pub fn local() -> u8 {
            use crate::lib2::digest;
            digest(1, 2)
        }
    }
}
pub mod lib2 {
    pub fn digest(a: u8, b: u8) -> u8 {
        a + b
    }
}
pub fn go() -> u8 {
    state::user::local() + state::user::go().name + state::cli() + state::other()
}
pub fn bad() -> usize {
    state::too_large() // ERROR this function takes 1 argument
}
