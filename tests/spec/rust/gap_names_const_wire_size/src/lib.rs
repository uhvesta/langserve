// gap: associated const `PatternID::SIZE` used as array length (`regex-automata/src/util/wire.rs:574,631`).
pub struct PatternID(u32);

impl PatternID {
    pub const SIZE: usize = core::mem::size_of::<u32>();

    pub fn from_ne_bytes(bytes: [u8; Self::SIZE]) -> Self {
        PatternID(u32::from_ne_bytes(bytes))
    }
}

pub fn read_pattern_id(slice: &[u8]) -> PatternID {
    let bytes: [u8; PatternID::SIZE] = slice[..PatternID::SIZE].try_into().unwrap();
//      ^ type: [u8; 4]
    PatternID::from_ne_bytes(bytes)
}
