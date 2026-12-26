// items/use-declarations: a use in a block applies to the whole block and shadows outer names.
pub mod m {
    pub fn f() -> i64 {
        1
    }
}
pub fn f() -> i8 {
    2
}
pub fn go() {
    {
        let a = f();
//          ^ type: i64
        use m::f;
    }
    let b = f();
//      ^ type: i8
}
