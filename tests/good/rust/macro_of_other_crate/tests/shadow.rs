#[allow(unused_macros)]
macro_rules! write { ($($t:tt)*) => { "write" }; }
#[test]
fn t() { assert_eq!(write!(1, 2), "write"); }
