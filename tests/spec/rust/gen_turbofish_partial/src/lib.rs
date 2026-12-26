// items/generics, paths: underscores in a turbofish and arguments on the type or method segment.
use std::collections::HashMap;
pub fn go() {
    let v = [1u8, 2].iter().map(|&x| u32::from(x)).collect::<Vec<_>>();
//      ^ type: Vec<u32>
    let m = HashMap::<_, i8>::from([("a", 1)]);
//      ^ type: HashMap<&str, i8>
    let s = "7".parse::<i128>();
//      ^ type: Result<i128, ParseIntError>
    let n = Vec::<u16>::new();
//      ^ type: Vec<u16>
    let o = Option::None::<char>;
//      ^ type: Option<char>
}
