pub struct Seen {
    #[cfg(feature = "alloc")]
    set: Vec<u8>,
    #[cfg(not(feature = "alloc"))]
    set: std::marker::PhantomData<u8>,
}
#[cfg(feature = "alloc")]
impl Seen {
    pub fn new() -> Seen { Seen { set: Vec::new() } }
    pub fn len(&self) -> usize { self.set.len() }
}
