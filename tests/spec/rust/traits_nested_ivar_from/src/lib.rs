// types: nested unique HOW_IMPL bound commits array element integer inference (`[127, 0, 0, 1]` -> `[u8; 4]`).
use std::net::SocketAddr;

pub fn addr() -> SocketAddr {
    let f = SocketAddr::from;
//      ^ type: fn(([u8; 4], u16)) -> std::net::SocketAddr {<std::net::SocketAddr as std::convert::From<([u8; 4], u16)>>::from}
    let a = f(([127, 0, 0, 1], 3000));
//      ^ type: SocketAddr
    let _ = a;
    SocketAddr::from(([127, 0, 0, 1], 3000))
}

pub fn direct() -> SocketAddr {
    let octets = [127, 0, 0, 1];
//      ^ type: [u8; 4]
    let port = 3000;
//      ^ type: u16
    SocketAddr::from((octets, port))
}
