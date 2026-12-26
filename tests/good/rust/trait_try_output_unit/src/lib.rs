pub trait Try { type Output; }
impl Try for Option<()> { type Output = (); }
pub trait Par: Sized {
    fn run<OP, R>(self, op: OP) -> R
    where
        OP: Fn(u32) -> R,
        R: Try<Output = ()>,
    {
        fn ok<R: Try<Output = ()>>(r: R) -> R { r }
        ok(op(1))
    }
}
