// orphan rules: a foreign trait and a foreign type for the other crate.
pub trait T {
    fn t(&self) -> u8;
}
pub struct F;
