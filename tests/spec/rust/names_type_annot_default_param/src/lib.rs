// types: default type parameter `S = ()` on `Router<S = ()>` resolves `Router`, `Router<i32>`, and `Router<_>`.
use std::marker::PhantomData;

pub struct Router<S = ()>(PhantomData<S>);

impl<S> Router<S> {
    pub fn new() -> Self {
        Router(PhantomData)
    }
}

pub fn make_default() {
    let r: Router = Router::new();
//      ^ type: Router
    let _ = r;
}

pub fn make_explicit() {
    let r: Router<i32> = Router::new();
//      ^ type: Router<i32>
    let _ = r;
}

pub fn make_hole() {
    let r: Router<_> = Router::<i32>::new();
//      ^ type: Router<i32>
    let _ = r;
}
