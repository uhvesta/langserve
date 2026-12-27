// names: calling `Response::new(1)` through `pub type Response<T = i32>` points to the alias declaration and types `r` as `Response<i32>`.
pub mod inner {
    pub struct Response<T>(pub T);
    impl<T> Response<T> {
        pub fn new(v: T) -> Self {
            Response(v)
        }
    }
}

pub type Response<T = i32> = inner::Response<T>;

pub fn make() -> Response {
    let r = Response::new(1);
//      ^ type: Response<i32>
//          ^ def: 11
    r
}
