// What macros on items write is not what stands there.
pub struct Lower<T>(pub T);
pub struct Text;
pub use mk::sql;

#[mk::sql]
extern "SQL" {
    fn lower(t: Text) -> Text;
}
pub fn call() -> Lower<&'static str> {
    lower::<&'static str>("a")
}

mod inner {
    use super::Text;
    #[crate::sql]
    extern "SQL" {
        fn upper(t: Text) -> Text;
    }
    pub fn call() {
        let _ = upper::<&'static str>("a");
    }
}

#[derive(mk::Multi)]
pub struct Conn;
pub fn make() -> self::multi_impl::Backend {
    use self::multi_impl::Backend;
    Backend
}

extern "C" {
    fn abs(n: i32) -> i32;
}
pub fn foreign() -> i32 {
    abs(1) // ERROR unsafe
}
