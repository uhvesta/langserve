// names: local macro_rules! wrapping item-level fn inside generated mod blocks (from tokio rt_test!).
pub struct Rt(pub i32);

impl Rt {
    pub fn enter(&self) -> i32 {
        self.0
    }
}

macro_rules! rt_test {
    ($($t:tt)*) => {
        pub mod sched_a {
            use super::*;
            $($t)*
            fn make_rt() -> Rt {
                Rt(1)
            }
        }
        pub mod sched_b {
            use super::*;
            $($t)*
            fn make_rt() -> Rt {
                Rt(2)
            }
        }
    };
}

rt_test! {
    pub fn run() -> i32 {
        let rt = make_rt();
        let v = rt.enter();
        //  ^ type: i32
        v
    }
}
