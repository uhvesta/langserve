// names: `#[cfg(any())]` disabled block inside a function body does not produce unresolved import errors.
pub fn go() -> i32 {
    #[cfg(any())]
    {
        use nonexistent_crate::Foo;
        let _ = Foo;
    }
    1
}
