// expressions/array: repeating needs a Copy element or a constant item.
pub const EMPTY: Vec<u8> = Vec::new();
pub fn ok() {
    let a = [EMPTY; 3];
//      ^ type: [Vec<u8>; 3]
    let b = [const { String::new() }; 2];
//      ^ type: [String; 2]
}
pub fn bad() {
    let v = Vec::<u8>::new();
    let a = [v; 3]; // ERROR Copy is not satisfied
}
