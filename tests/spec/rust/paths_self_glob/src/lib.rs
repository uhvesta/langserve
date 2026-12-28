// `self::x` in an inline module finds what the module itself brings in without `pub`.
mod row {
    pub struct Row(pub u8);
}
pub mod by_glob {
    use super::*;
    pub type R = self::row::Row;
    pub fn f(r: R) -> u8 {
        let s = self::row::Row(1);
        r.0 + s.0
    }
}
pub mod by_name {
    use crate::row;
    pub type R = self::row::Row;
}
pub mod not_there {
    pub type R = self::row::Row; // ERROR nothing brings it in here
}
