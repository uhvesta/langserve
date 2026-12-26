// orphan rules across crates: one side of an impl has to be local.
pub struct Mine;
impl lib::T for Mine {
    fn t(&self) -> u8 {
        1
    }
}
impl lib::T for Vec<Mine> { // ERROR only traits defined in the current crate
    fn t(&self) -> u8 {
        2
    }
}
impl lib::T for lib::F { // ERROR only traits defined in the current crate
    fn t(&self) -> u8 {
        3
    }
}
impl lib::F { // ERROR cannot define inherent impl for a foreign type
    pub fn x(&self) {}
}
