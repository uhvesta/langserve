// names: primitive `str::to_owned` is not shadowed by a glob-imported `mod str`.
pub mod m {
    pub mod str {}
}

use m::*;

pub fn to_owned_opt(s: Option<&str>) -> Option<String> {
    let out = s.map(str::to_owned);
//      ^ type: Option<String>
    out
}
