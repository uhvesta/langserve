pub fn f() -> u32 {
    #[cfg(not(some_tool))]
    { 1 }
    #[cfg(some_tool)]
    {
        loom::lazy_static! { static ref X: u32 = 1; }
        *X
    }
}
