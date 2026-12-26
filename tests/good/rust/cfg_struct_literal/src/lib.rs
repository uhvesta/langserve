pub struct Map { map: Vec<u8> }
impl Map {
    pub fn with_capacity(capacity: usize) -> Map {
        Map {
            #[cfg(not(feature = "order"))]
            map: {
                let _ = capacity;
                Vec::new()
            },
            #[cfg(feature = "order")]
            map: Vec::with_capacity(capacity),
        }
    }
}
pub static L: Map = Map {
    #[cfg(target_endian = "big")]
    map: Vec::new(),
    #[cfg(target_endian = "little")]
    map: Vec::new(),
};
