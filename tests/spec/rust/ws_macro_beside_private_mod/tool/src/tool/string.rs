#[macro_export]
macro_rules! tool {
    ($e:expr) => {
        $crate::Tool($e)
    };
}
pub struct Tool(pub u8);
