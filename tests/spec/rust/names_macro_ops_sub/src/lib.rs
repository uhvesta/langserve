// names: macro-generated operator trait impl using $sym:tt (from rust-analyzer text-size).
use core::ops::Sub;
#[derive(Copy, Clone)]
pub struct TextSize(pub u32);
macro_rules! ops {
    (impl $op:ident for $t:ident by fn $m:ident = $sym:tt) => {
        impl $op for $t {
            type Output = $t;
            fn $m(self, rhs: $t) -> $t { TextSize(self.0 $sym rhs.0) }
        }
    };
}
ops!(impl Sub for TextSize by fn sub = -);
pub fn diff(a: TextSize, b: TextSize) -> TextSize {
    let d = a - b;
//      ^ type: TextSize
    d
}
