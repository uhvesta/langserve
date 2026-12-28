// const_eval: what is worked out at compile time calls const functions only; a closure in it runs later.
use std::sync::LazyLock;
pub struct S(pub u8);
impl S {
    pub const fn new(a: u8) -> S {
        S(a)
    }
    pub fn slow() -> S {
        S(plain())
    }
    pub fn get(&self) -> u8 {
        self.0
    }
    pub const fn both(&self) -> u8 {
        self.get() // ERROR cannot call non-const method
    }
}
pub fn plain() -> u8 {
    1
}
pub static LATER: LazyLock<S> = LazyLock::new(|| S(plain()));
pub static POINTER: fn() -> u8 = plain;
pub static FIRST: S = S::new(2);
pub static SLOW: S = S::slow(); // ERROR cannot call non-const associated function
pub const fn inner() -> u8 {
    fn within() -> u8 {
        plain()
    }
    let _: fn() -> u8 = within;
    3
}
pub fn normal() -> u8 {
    const N: u8 = inner();
    let c = |_: u8| plain();
    N + c(1)
}
macro_rules! lazily {
    ($(static ref $n:ident: $t:ty = $e:expr;)*) => {
        $(pub static $n: LazyLock<$t> = LazyLock::new(|| $e);)*
    };
}
lazily! {
    static ref LAZY: S = S::slow();
    static ref BLOCK: S = {
        S(plain())
    };
}
thread_local! {
    static PER_THREAD: S = S::slow();
}
pub fn threads() -> u8 {
    thread_local! {
        static INNER: S = S(plain());
    }
    INNER.with(|s| s.get()) + PER_THREAD.with(|s| s.get()) + LAZY.get() + BLOCK.get()
}
pub static AFTER: u8 = plain(); // ERROR cannot call non-const function
