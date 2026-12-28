#[macro_export]
macro_rules! arg {
    ($e:expr) => {{
        let a = $crate::Arg($e);
        a
    }};
}
