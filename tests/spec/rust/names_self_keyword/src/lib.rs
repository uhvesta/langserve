// names/scopes, Self: Self names the impl's type in types, constructors and patterns.
pub struct W<T>(pub T);
impl<T: Copy> W<T> {
    pub fn pair(self) -> (Self, Self) {
        let Self(t) = self;
        (Self(t), W(t))
    }
    pub fn other() -> W<u8> {
        W(0u8)
    }
    pub fn bad(t: T) -> W<u8> {
        Self(1u8) // ERROR mismatched types
    }
}
pub enum E {
    A,
    B(u8),
}
impl E {
    pub fn flip(&self) -> Self {
        match *self {
            Self::A => Self::B(1),
            Self::B(_) => Self::A,
        }
    }
}
pub fn free() -> Self { // ERROR Self is only available in impls, traits and types
    loop {}
}
