// names: a struct written or matched through a type alias points to the alias, as rustc does (from rust-analyzer's `InFile`).
pub struct Wrapper<K, T> {
    pub id: K,
    pub value: T,
}
pub type InFile<T> = Wrapper<u32, T>;

pub fn make() -> InFile<bool> {
    InFile { id: 1, value: true }
//  ^ def: 6
}

pub fn take(x: InFile<bool>) -> bool {
    let InFile { id, value } = x;
//      ^ def: 6
//               ^ type: u32
    let w = Wrapper { id, value };
//          ^ def: 2
    w.value
}
