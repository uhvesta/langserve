// A macro called with items writes more than them: impls beside the struct, some in a `const _`.
#[macro_export]
macro_rules! flags {
    ($(#[$outer:meta])* $vis:vis struct $Name:ident: $T:ty { $(const $Flag:ident = $value:expr;)* } $($rest:tt)*) => {
        $(#[$outer])*
        $vis struct $Name($T);
        impl $Name {
            $(pub const $Flag: Self = Self($value);)*
        }
        const _: () = {
            pub struct Inner($T);
            impl Inner {
                pub fn some(&self) -> bool {
                    self.0 != 0
                }
            }
            impl $Name {
                pub const fn empty() -> Self {
                    Self(0)
                }
                pub const fn bits(&self) -> $T {
                    self.0
                }
                pub fn contains(&self, other: Self) -> bool {
                    Inner(self.0 & other.0).some()
                }
            }
            impl core::ops::BitOr for $Name {
                type Output = Self;
                fn bitor(self, other: Self) -> Self {
                    Self(self.0 | other.0)
                }
            }
        };
        $crate::flags! { $($rest)* }
    };
    () => {};
}
flags! {
    #[derive(Clone, Copy, PartialEq)]
    pub struct Perm: u32 {
        const READ = 1 << 0;
        const WRITE = 1 << 1;
    }

    #[derive(Clone, Copy)]
    pub struct Wide: u64 {
        const ALL = !0;
    }
}
pub mod uses;
pub fn here(w: Wide) {
    let a = Wide::empty();
//      ^ type: Wide
    let b = (w | Wide::ALL).bits();
//      ^ type: u64
    let c = w.contains(a);
//      ^ type: bool
    let _ = (b, c);
}
