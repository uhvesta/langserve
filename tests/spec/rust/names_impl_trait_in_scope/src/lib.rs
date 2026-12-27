// names: `impl m::RequestId for Outer` brings `m::RequestId` into scope inside its body without `use m::RequestId;`.
pub mod m;

pub enum Outer {
    A(m::Inner),
}

impl m::RequestId for Outer {
    fn request_id(&self) -> Option<&str> {
        match self {
            Outer::A(e) => e.request_id(),
        }
    }
}
