// conditional-compilation: of the branches of `cfg_if!` an ordinary build has one.
macro_rules! cfg_if {
    (if #[cfg($a:meta)] { $($x:item)* } else if #[cfg($b:meta)] { $($y:item)* } else { $($z:item)* }) => {
        $(#[cfg($a)] $x)* $(#[cfg(all(not($a), $b))] $y)* $(#[cfg(not(any($a, $b)))] $z)*
    };
}
cfg_if! {
    if #[cfg(windows)] {
        mod windows { pub fn name() -> u16 { 2 } }
        pub use windows::name;
    } else if #[cfg(unix)] {
        mod unix {
            pub fn name() -> u8 { 1 } }
        pub use unix::name;
    } else {
        mod other { pub fn name() -> u32 { 3 } }
        pub use other::name;
    }
}
pub fn go() -> u8 {
    name()
//  ^ def: 13
}
