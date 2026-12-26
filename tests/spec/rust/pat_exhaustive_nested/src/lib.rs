// patterns, exhaustiveness: combinations of tuple positions, guards and uninhabited types.
pub enum Never {}
pub fn ok(a: (bool, Option<bool>), r: Result<u8, Never>) -> u8 {
    let Ok(n) = r;
//         ^ type: u8
    n + match a {
        (true, Some(_)) | (false, None) => 0,
        (true, None) => 1,
        (false, Some(true)) => 2,
        (false, Some(false)) => 3,
    }
}
pub fn missing(a: (bool, bool)) -> u8 {
    match a { // ERROR non-exhaustive patterns
        (true, _) => 0,
        (_, true) => 1,
    }
}
pub fn guards(a: bool) -> u8 {
    match a { // ERROR non-exhaustive patterns
        true => 0,
        x if !x => 1,
    }
}
