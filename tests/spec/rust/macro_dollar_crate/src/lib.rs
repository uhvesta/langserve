// macros-by-example: $crate reaches the defining crate even when the name is shadowed locally.
pub fn helper() -> u8 {
    1
}
#[macro_export]
macro_rules! call {
    () => {
        $crate::helper()
    };
}
pub mod m {
    pub fn helper() -> &'static str {
        "local"
    }
    pub fn go() {
        let v = call!();
//          ^ type: u8
        let w = helper();
//          ^ type: &str
    }
}
