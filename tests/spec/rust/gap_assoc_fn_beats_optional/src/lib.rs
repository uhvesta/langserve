// types: of two traits with an associated function of one name, the one with impls that fit the type
// beats the one that only might have some, whichever is declared first.
pub struct Request;
pub struct Bytes;
pub struct Raw;
pub struct Rejected;
pub struct ViaParts;
pub struct ViaRequest;

pub trait OptionalFrom<S>: Sized {
    fn from_request(req: Request, state: &S) -> Result<Option<Self>, Rejected>;
}
pub trait FromParts<S>: Sized {
    fn from_parts(state: &S) -> Result<Self, Rejected>;
}
pub trait FromRequest<S, M = ViaRequest>: Sized {
    fn from_request(req: Request, state: &S) -> Result<Self, Rejected>;
}
pub trait LateOptional<S>: Sized {
    fn from_raw(state: &S) -> Result<Option<Self>, Rejected>;
}
pub trait FromRaw<S, M = ViaRequest>: Sized {
    fn from_raw(state: &S) -> Result<Self, Rejected>;
}
impl<S: Send + Sync, T: FromParts<S>> FromRequest<S, ViaParts> for T {
    fn from_request(_req: Request, state: &S) -> Result<Self, Rejected> {
        T::from_parts(state)
    }
}
impl<S: Send + Sync> FromRequest<S> for Bytes {
    fn from_request(_req: Request, _state: &S) -> Result<Self, Rejected> {
        Ok(Bytes)
    }
}
impl<S: Send + Sync, T: FromParts<S>> FromRaw<S, ViaParts> for T {
    fn from_raw(state: &S) -> Result<Self, Rejected> {
        T::from_parts(state)
    }
}
impl<S: Send + Sync> FromRaw<S> for Bytes {
    fn from_raw(_state: &S) -> Result<Self, Rejected> {
        Ok(Bytes)
    }
}

macro_rules! parts {
    ($($t:ident)*) => { $(
        impl<S> FromParts<S> for $t {
            fn from_parts(_state: &S) -> Result<Self, Rejected> { Ok($t) }
        }
        impl<S> OptionalFrom<S> for $t {
            fn from_request(_req: Request, _state: &S) -> Result<Option<Self>, Rejected> { Ok(Some($t)) }
        }
        impl<S> LateOptional<S> for $t {
            fn from_raw(_state: &S) -> Result<Option<Self>, Rejected> { Ok(Some($t)) }
        }
    )* };
}
parts! { Raw }

pub fn both<S: Send + Sync>(req: Request, state: &S) -> Result<(), Rejected> {
    let a = Bytes::from_request(req, state)?;
//      ^ type: Bytes
    let b = Bytes::from_raw(state)?;
//      ^ type: Bytes
    let _ = (a, b);
    Ok(())
}
