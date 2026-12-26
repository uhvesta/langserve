macro_rules! flags {
    ($(#[$o:meta])* struct $n:ident: $t:ty { $(const $f:ident = $v:expr;)* }) => {
        $(#[$o])* pub struct $n($t);
        impl $n { $(pub const $f: $n = $n($v);)* pub fn bits(&self) -> $t { self.0 } }
    };
}
flags! { #[derive(Clone)] struct Flags10: u32 { const A = 1; const B = 2; } }
impl std::str::FromStr for Flags10 {
    type Err = std::num::ParseIntError;
    fn from_str(s: &str) -> Result<Self, Self::Err> { Ok(Flags10(s.parse()?)) }
}
