// names/preludes: module items shadow prelude names, and the prelude stays reachable by path.
pub mod m {
    pub enum Option<T> {
        Some(T),
        Nothing,
    }
    pub type Result = core::result::Result<u8, String>;
    pub fn go() -> u8 {
        let o = Option::Some(1u8);
//          ^ type: Option<u8>
        let s = Some(2u8);
//          ^ type: std::option::Option<u8>
        let r: Result = Ok(3);
        let v = match o {
            Option::Some(v) => v,
            Option::Nothing => 0,
        };
        v + s.unwrap() + r.unwrap()
    }
}
pub fn outside() -> Option<u8> {
    Some(m::go())
}
