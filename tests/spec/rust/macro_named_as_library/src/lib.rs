// A macro with the name of one of the library's, called by its path.
pub mod data {
    pub struct Data(pub u8);
    #[macro_export]
    macro_rules! file_ {
        ($x:expr) => {
            $crate::data::Data($x)
        };
    }
    pub use file_ as file;
    pub use missing_::line;
    mod missing_ {
        #[macro_export]
        macro_rules! line_ {
            ($x:expr) => {
                ($x, true)
            };
        }
        pub use line_ as line;
    }
}
pub fn go() {
    let a = data::file!(3);
//      ^ type: Data
    let b = data::line!('c');
//      ^ type: (char, bool)
    let c = std::file!();
//      ^ type: &str
    let d = line!();
//      ^ type: u32
    let _ = (a, b, c, d);
}
