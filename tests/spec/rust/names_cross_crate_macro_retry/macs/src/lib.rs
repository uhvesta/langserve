#[macro_export]
macro_rules! my_ready {
    ($e:expr) => {{
        use core::task::Poll;
        match $e {
            Poll::Ready(v) => v,
            Poll::Pending => panic!("pending"),
        }
    }};
}

#[macro_export]
macro_rules! my_ready_eq {
    ($e:expr, $expect:expr) => {{
        let val = $crate::my_ready!($e);
        assert_eq!(val, $expect)
    }};
}
