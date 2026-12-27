// types: trait-method fn-item display (`{<T as Tr>::f}` path prefix formatting).
use std::net::SocketAddr;

pub trait Insertable<Tab> {
    type Values;
    fn values(self) -> Self::Values;
}

pub fn refs<'a, T, Tab>(xs: &'a [T; 2])
where
    &'a T: Insertable<Tab>,
{
    let f = xs.iter().map(Insertable::values);
//      ^ type: std::iter::Map<std::slice::Iter<'_, T>, fn(&T) -> <&T as Insertable<Tab>>::Values {<&T as Insertable<Tab>>::values}>
    let _ = f;
}

pub fn addr() -> SocketAddr {
    let f = SocketAddr::from;
//      ^ type: fn(([u8; 4], u16)) -> std::net::SocketAddr {<std::net::SocketAddr as std::convert::From<([u8; 4], u16)>>::from}
    f(([127, 0, 0, 1], 3000))
}
