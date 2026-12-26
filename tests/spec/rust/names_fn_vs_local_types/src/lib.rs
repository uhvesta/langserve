// names: a local closure or variable shadows a function, a type path still reaches the item.
pub fn size() -> u8 {
    1
}
pub struct size {
    pub v: i64,
}
pub fn go(size: size) -> i64 {
    let v = size.v;
//      ^ type: i64
//          ^ def: 8
    v
}
