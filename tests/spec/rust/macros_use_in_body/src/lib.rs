// macros-by-example: scoped hygienic `use` inside function-body macro expansions (from tokio-test assert_ready!).
macro_rules! assert_ready {
    ($e:expr) => {{
        use core::task::Poll;
        match $e {
            Poll::Ready(v) => v,
            Poll::Pending => panic!("pending"),
        }
    }};
}

macro_rules! pick_ready {
    ($e:expr) => {{
        use core::task::{Poll, Poll as P};
        match $e {
            Poll::Ready(v) => v,
            P::Pending => panic!("pending"),
        }
    }};
}

pub fn check(p: core::task::Poll<i32>, q: core::task::Poll<bool>) -> (i32, bool) {
    let a = assert_ready!(p);
    //  ^ type: i32
    let b = pick_ready!(q);
    //  ^ type: bool
    (a, b)
}

pub fn hygiene(x: core::task::Poll<u8>) -> u8 {
    #[allow(non_snake_case)]
    let Poll = x;
    let v = assert_ready!(Poll);
    //  ^ type: u8
    v
}
