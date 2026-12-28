// macros-by-example, scope: a macro is known from its end to the end of its module, and past that through macro_use alone.
pub mod before {
    pub fn go() -> u8 {
        crate::shown!()
    }
}
#[macro_export]
macro_rules! shown {
    () => {
        1u8
    };
}
pub mod plain {
    macro_rules! kept {
        () => {
            1u8
        };
    }
    pub mod within {
        pub fn go() -> u8 {
            kept!() + shown!()
        }
    }
}
#[macro_use]
pub mod outer {
    #[macro_use]
    pub mod inner {
        macro_rules! let_out {
            () => {
                1u8
            };
        }
    }
}
pub fn go() -> u8 {
    macro_rules! own {
        () => {
            2u8
        };
    }
    own!() + let_out!() + shown!()
}
pub fn bad() -> u8 {
    kept!() // ERROR cannot find macro
}
