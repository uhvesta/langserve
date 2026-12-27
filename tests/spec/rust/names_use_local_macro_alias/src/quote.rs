macro_rules! quote_ {
    ($e:expr) => { $e + 1 };
}
pub(crate) use quote_ as quote;
