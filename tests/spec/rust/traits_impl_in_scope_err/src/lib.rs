// errors: impl Trait brings only Trait into scope (cross-file), not supertraits or sibling functions.
mod m;

pub enum Error {
    A(m::Inner),
}

impl m::Sup for Error {}

impl m::RequestId for Error {
    fn request_id(&self) -> Option<&'static str> {
        match self {
            Self::A(e) => {
                let _ = e.sup(); // ERROR no method named `sup` found for struct `Inner`
                e.request_id()
            }
        }
    }
}

pub fn outside(x: m::Inner) {
    let _ = x.request_id(); // ERROR no method named `request_id` found for struct `Inner`
}
