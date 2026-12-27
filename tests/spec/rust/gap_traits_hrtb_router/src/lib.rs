// types: HRTB service bound and default generic type parameter (`Router<S = ()>`).
use std::marker::PhantomData;

pub struct Incoming<'a, L>(&'a L);
pub trait Service<Req> {
    type Response;
    fn call(&self, req: Req) -> Self::Response;
}
pub struct Router<S = ()>(PhantomData<S>);
impl<S> Router<S> {
    pub fn new() -> Self {
        Self(PhantomData)
    }
}
impl Router<()> {
    pub fn into_unit(self) -> () {}
}

pub fn serve<L, M>(l: L, m: M)
where
    for<'a> M: Service<Incoming<'a, L>>,
{
    let _ = m.call(Incoming(&l));
    let r = Router::<()>::new();
//      ^ type: Router
    let _ = r.into_unit();
    let d: Router = Router::new();
//      ^ type: Router
    let _ = d;
}
