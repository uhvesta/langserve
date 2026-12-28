// types: the bounds of an `impl Trait` are shown as they were written, with the types put in; what
// comes out of them is worked out.
use std::future::Future;

pub trait FromText: Sized {
    type Rejection;
}
impl FromText for String {
    type Rejection = u8;
}
pub fn extract<E: FromText>() -> impl Future<Output = Result<E, E::Rejection>> {
    async { loop {} }
}

pub async fn takes() {
    let f = extract::<String>;
//      ^ type: fn() -> impl Future<Output = Result<String, <String as FromText>::Rejection>> {extract}
    let r = f().await;
//      ^ type: Result<String, u8>
    let _ = r;
}
