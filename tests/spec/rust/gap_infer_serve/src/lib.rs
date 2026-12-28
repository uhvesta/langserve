// types: what a bound with `for<'a>` asks of the response type picks the open parameters.
use std::marker::PhantomData;

pub struct Request<B>(pub B);
pub struct Response<B>(pub B);
pub struct Body;
pub enum Infallible {}
pub trait Listener {
    type Io;
}
pub struct Tcp;
impl Listener for Tcp {
    type Io = u8;
}
pub trait Service<Req> {
    type Response;
    type Error;
    fn call(&mut self, req: Req) -> Result<Self::Response, Self::Error>;
}
impl<S: Service<R> + ?Sized, R> Service<R> for &mut S {
    type Response = S::Response;
    type Error = S::Error;
    fn call(&mut self, req: R) -> Result<S::Response, S::Error> {
        (**self).call(req)
    }
}
impl<S: Service<R> + ?Sized, R> Service<R> for Box<S> {
    type Response = S::Response;
    type Error = S::Error;
    fn call(&mut self, req: R) -> Result<S::Response, S::Error> {
        (**self).call(req)
    }
}

pub mod serve {
    pub use super::Listener;
    use super::*;
    pub struct IncomingStream<'a, L: Listener> {
        pub io: &'a L::Io,
    }
    pub struct Serve<L, M, S, B> {
        pub listener: L,
        pub make: M,
        pub marker: PhantomData<fn(B) -> S>,
    }
    pub fn serve<L, M, S, B>(listener: L, make: M) -> Serve<L, M, S, B>
    where
        L: Listener,
        M: for<'a> Service<IncomingStream<'a, L>, Error = Infallible, Response = S>,
        S: Service<Request<Body>, Response = Response<B>, Error = Infallible> + Clone + Send + 'static,
        B: Send + 'static,
    {
        Serve { listener, make, marker: PhantomData }
    }
}

pub use self::router::Router;
pub use self::serve::serve;
pub mod router;

pub fn known(router: Router) {
    let a = serve(Tcp, router.clone());
//      ^ type: Serve<Tcp, Router, Router, Body>
    let _ = a;
}

pub fn open() {
    let b = serve(Tcp, Router::new());
//      ^ type: Serve<Tcp, Router, Router, Body>
    let _ = b;
}
