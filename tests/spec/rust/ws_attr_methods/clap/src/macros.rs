#[macro_export]
macro_rules! arg {
    ($x:expr) => {
        $crate::Arg($x)
    };
}
#[macro_export]
macro_rules! str {
    () => {
        0
    };
}
