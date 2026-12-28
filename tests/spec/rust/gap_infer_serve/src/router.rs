use std::marker::PhantomData;
use crate::*;

pub struct Router<S = ()>(PhantomData<S>);
impl<S> Clone for Router<S> {
    fn clone(&self) -> Self {
        Router(PhantomData)
    }
}
impl<S> Router<S> {
    pub fn new() -> Self {
        Router(PhantomData)
    }
}
const _: () = {
    use crate::serve;

    impl<L> Service<serve::IncomingStream<'_, L>> for Router<()>
    where
        L: serve::Listener,
    {
        type Response = Self;
        type Error = Infallible;
        fn call(&mut self, _req: serve::IncomingStream<'_, L>) -> Result<Self::Response, Self::Error> {
            let r: Self::Response = self.clone();
//              ^ type: Router
            Ok(r)
        }
    }
};
impl<B> Service<Request<B>> for Router<()> {
    type Response = Response<Body>;
    type Error = Infallible;
    fn call(&mut self, _req: Request<B>) -> Result<Response<Body>, Infallible> {
        Ok(Response(Body))
    }
}
