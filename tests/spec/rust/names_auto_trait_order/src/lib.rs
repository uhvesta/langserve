use std::panic::{RefUnwindSafe, UnwindSafe};

pub fn mk(f: Box<dyn Fn() -> i32 + Send + Sync + UnwindSafe + RefUnwindSafe>) {
    let g = f;
//      ^ type: Box<dyn Fn() -> i32 + Send + Sync + RefUnwindSafe + UnwindSafe>
    let _ = g;
}
