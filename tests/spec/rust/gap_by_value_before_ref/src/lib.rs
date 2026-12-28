// types: a trait with an impl for `&mut S` too is asked for the receiver by value first.
use std::marker::PhantomData;

pub trait Sink<Item> {
    type Error;
}
impl<S: ?Sized + Sink<Item> + Unpin, Item> Sink<Item> for &mut S {
    type Error = S::Error;
}
pub struct Poll<T>(PhantomData<T>);
impl<T: Send> Sink<T> for Poll<T> {
    type Error = u8;
}
pub struct MapErr<S, F>(S, F);
impl<S: Sink<I>, F: FnOnce(S::Error) -> E, I, E> Sink<I> for MapErr<S, F> {
    type Error = E;
}
pub trait SinkExt<Item>: Sink<Item> {
    fn map_err<E, F>(self, f: F) -> MapErr<Self, F>
    where
        F: FnOnce(Self::Error) -> E,
        Self: Sized,
    {
        MapErr(self, f)
    }
    fn send(&mut self, item: Item) {
        let _ = item;
    }
}
impl<T: ?Sized, Item> SinkExt<Item> for T where T: Sink<Item> {}
pub fn sinks(p: Poll<String>) {
    let mut a = p.map_err(|_| 1u16);
//          ^ type: MapErr<Poll<String>, closure fn(u8) -> u16>
    a.send(String::new());
}

pub struct Request<B>(pub B);
pub struct Body;
pub struct Stream<'a, L>(&'a L);
pub trait Service<R> {
    type Response;
}
impl<S: Service<R> + ?Sized, R> Service<R> for &mut S {
    type Response = S::Response;
}
impl<S: Service<R> + ?Sized, R> Service<R> for Box<S> {
    type Response = S::Response;
}
pub struct Oneshot<S, R>(S, R);
pub trait ServiceExt<R>: Service<R> {
    fn oneshot(self, req: R) -> Oneshot<Self, R>
    where
        Self: Sized,
    {
        Oneshot(self, req)
    }
}
impl<T: ?Sized, R> ServiceExt<R> for T where T: Service<R> {}
pub struct Router<S = ()>(PhantomData<S>);
impl<S> Router<S> {
    pub fn new() -> Self {
        Router(PhantomData)
    }
    pub fn nest(self, r: Router<S>) -> Self {
        let _ = r;
        self
    }
}
impl<B: Send> Service<Request<B>> for Router<()> {
    type Response = u8;
}
impl<L> Service<Stream<'_, L>> for Router<()> {
    type Response = Self;
}
pub fn once(r: Request<Body>) {
    let b = Router::new().oneshot(r);
//      ^ type: Oneshot<Router, Request<Body>>
    let _ = b;
}
pub fn once_named(q: Router, r: Request<Body>) {
    let b = q.oneshot(r);
//      ^ type: Oneshot<Router, Request<Body>>
    let _ = b;
}
