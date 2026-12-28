// names: a method named by an argument of a macro that writes functions is the one the receiver has (from tokio's write_int tests).
pub struct Mock(pub Vec<u8>);

pub mod ext;
use ext::Tail;

pub trait WriteExt {
    fn write_u32(&mut self, n: u32) -> usize;
}

impl WriteExt for Mock {
    fn write_u32(&mut self, n: u32) -> usize {
        self.0.extend(n.to_be_bytes());
        4
    }
}

macro_rules! number {
    ($name:ident, $write:ident, $value:expr) => {
        pub fn $name() -> usize {
            let mut writer = Mock(Vec::new());
            let mut other = Mock(Vec::new());
            writer.$write($value) + other.$write($value)
        }
    };
}

number!(one, write_u32, 42u32);
//           ^ def: 8

macro_rules! tail {
    ($name:ident, $write:ident) => {
        pub fn $name(mut writer: Mock) -> usize {
            writer.$write()
        }
    };
}

tail!(two, write_tail);
//         ^ def: src/ext.rs:2
