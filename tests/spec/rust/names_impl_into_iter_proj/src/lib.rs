// types: closure parameter type projected from `impl IntoIterator<Item = u8>` through `.into_iter().fold(...)` (from rust-analyzer).
pub fn first(xs: impl IntoIterator<Item = u8>) -> u8 {
    let a = xs.into_iter().fold(0u8, |acc, x| acc + x);
//                                         ^ type: u8
    a
}
