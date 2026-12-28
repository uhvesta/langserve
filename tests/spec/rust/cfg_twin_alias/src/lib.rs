// One alias for each build: what a function that uses it returns is of its own build.
pub struct Lite;
pub struct Big;
pub struct Third;
#[cfg(not(feature = "big"))]
pub type Conn = Lite;
#[cfg(feature = "big")]
pub type Conn = Big;
#[cfg(not(feature = "big"))]
pub fn connect() -> Conn {
    Lite
}
#[cfg(feature = "big")]
pub fn connect() -> Conn {
    Big
}
#[cfg(feature = "big")]
pub fn again() -> Conn {
    let c: Big = connect();
    c
}
pub fn other() -> Lite {
    Third // ERROR no build has this
}
