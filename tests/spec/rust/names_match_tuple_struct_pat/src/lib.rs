// Mirrors axum/src/form.rs:84:
// `match req.extract() { Ok(RawForm(bytes)) => ... }`
// The tuple-struct pattern `RawForm(bytes)` inside `Ok(...)` must unify the
// unresolved generic `T` of `extract<T>()` to `RawForm`, giving `bytes: Vec<u8>`.

pub struct RawForm(pub Vec<u8>);

pub struct Req;

impl Req {
    pub fn extract<T>(&self) -> Result<T, ()> {
        todo!()
    }
}

pub fn f(req: Req) {
    match req.extract() {
        Ok(RawForm(bytes)) => {
            let b = bytes;
//              ^ type: Vec<u8>
            let _ = b;
        }
        Err(_) => {}
    }
}
