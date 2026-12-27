// types: implementing a path-qualified trait from another module/file brings that trait into scope inside its impl block.
mod m;

pub enum Error {
    A(m::Inner),
}

impl m::RequestId for Error {
    fn request_id(&self) -> Option<&'static str> {
        match self {
            Self::A(e) => {
                let id = e.request_id();
//                  ^ type: Option<&str>
                let ok = e.other();
//                  ^ type: bool
                let _ = ok;
                id
            }
        }
    }
}
