// types: what a function takes picks the impl written for functions of so many parameters.
use std::future::Future;
use std::marker::PhantomData;

pub struct Request<B>(pub B);
pub struct Response<B>(pub B);
pub struct Body;
pub struct Parts;
pub trait FromParts {}
impl FromParts for Parts {}
impl FromParts for u8 {}

pub struct HandlerService<H, T, S>(H, PhantomData<(T, S)>);
pub trait Handler<T, S>: Sized {}
impl<F, Fut, S> Handler<((),), S> for F
where
    F: FnOnce() -> Fut + Clone + Send,
    Fut: Future<Output = ()> + Send,
{
}
impl<F, Fut, S, A> Handler<(A,), S> for F
where
    F: FnOnce(A) -> Fut + Clone + Send,
    Fut: Future<Output = ()> + Send,
    A: FromParts,
{
}
impl<F, Fut, S, A, B> Handler<(A, B), S> for F
where
    F: FnOnce(A, B) -> Fut + Clone + Send,
    Fut: Future<Output = ()> + Send,
    A: FromParts,
    B: FromParts,
{
}
pub trait WithoutState<T>: Handler<T, ()> {
    fn into_make(self) -> HandlerService<Self, T, ()> {
        HandlerService(self, PhantomData)
    }
}
impl<H, T> WithoutState<T> for H where H: Handler<T, ()> {}

async fn none() {}
async fn one(p: Parts) {
    let _ = p;
}
async fn two(p: Parts, n: u8) {
    let _ = (p, n);
}
pub fn handlers() {
    let a = none.into_make();
//      ^ type: HandlerService<fn() -> impl Future<Output = ()> {none}, ((),), ()>
    let b = one.into_make();
//      ^ type: HandlerService<fn(Parts) -> impl Future<Output = ()> {one}, (Parts,), ()>
    let c = two.into_make();
//      ^ type: HandlerService<fn(Parts, u8) -> impl Future<Output = ()> {two}, (Parts, u8), ()>
    let _ = (a, b, c);
}

pub struct Mapped<S, F, T>(S, F, PhantomData<T>);
pub struct Layer<F, T>(F, PhantomData<T>);
pub fn map<F, T>(f: F) -> Layer<F, T> {
    Layer(f, PhantomData)
}
pub trait Layered<S> {
    type Service;
}
impl<S, F, T> Layered<S> for Layer<F, T> {
    type Service = Mapped<S, F, T>;
}
pub trait Service<R> {
    type Response;
}
pub struct Route;
impl Service<Request<Body>> for Route {
    type Response = Response<Body>;
}
impl<S, F, Fut, B> Service<Request<B>> for Mapped<S, F, ()>
where
    S: Service<Request<B>>,
    F: FnOnce(Request<B>) -> Fut,
    Fut: Future,
{
    type Response = Response<Body>;
}
impl<S, F, Fut, A, B> Service<Request<B>> for Mapped<S, F, (A,)>
where
    S: Service<Request<B>>,
    F: FnOnce(A, Request<B>) -> Fut,
    A: FromParts,
    Fut: Future,
{
    type Response = Response<Body>;
}
pub fn layer<L>(l: L)
where
    L: Layered<Route>,
    L::Service: Service<Request<Body>>,
{
    let _ = l;
}
async fn add<B>(r: Request<B>) -> Request<B> {
    r
}
pub fn layers() {
    let l = map(add);
//      ^ type: Layer<fn(Request<Body>) -> impl Future<Output = Request<Body>> {add}, ()>
    layer(l);
    layer(map(|p: Parts, r| {
//                       ^ type: Request<Body>
        let _ = p;
        add(r)
    }));
}
