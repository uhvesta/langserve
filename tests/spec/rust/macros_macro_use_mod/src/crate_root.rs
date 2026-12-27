macro_rules! crate_root {
    () => {
        pub mod inner {
            pub fn value() -> i32 {
                42
            }
        }
        pub use crate::inner::value;
    };
}
