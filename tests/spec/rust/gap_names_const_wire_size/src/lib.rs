// gap: associated const `PatternID::SIZE` via `size_of::<SmallIndex>()` used as array length (`regex-automata/src/util/wire.rs:574,631`).
pub struct SmallIndex(u32);

impl SmallIndex {
    pub const SIZE: usize = core::mem::size_of::<SmallIndex>();
}

pub struct PatternID(SmallIndex);

impl PatternID {
    pub const SIZE: usize = SmallIndex::SIZE;

    pub fn from_ne_bytes(bytes: [u8; Self::SIZE]) -> Self {
        PatternID(SmallIndex(u32::from_ne_bytes(bytes)))
    }
}

pub fn read_pattern_id(slice: &[u8]) -> PatternID {
    let bytes: [u8; PatternID::SIZE] = slice[..PatternID::SIZE].try_into().unwrap();
//      ^ type: [u8; 4]
    PatternID::from_ne_bytes(bytes)
}
