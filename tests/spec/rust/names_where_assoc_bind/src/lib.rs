pub struct Req;
pub struct Resp<B>(B);
pub struct Body;
pub struct Router;
pub struct Serve<M, S, B>(M, S, B);

pub trait Service<R> {
    type Response;
}

impl Service<i32> for Router {
    type Response = Router;
}

impl Service<Req> for Router {
    type Response = Resp<Body>;
}

pub fn serve<M, S, B>(m: M) -> Serve<M, S, B>
where
    M: Service<i32, Response = S>,
    S: Service<Req, Response = Resp<B>>,
{
    let _ = m;
    todo!()
}

pub fn run(r: Router) {
    let s = serve(r);
//      ^ type: Serve<Router, Router, Body>
    let _ = s;
}
