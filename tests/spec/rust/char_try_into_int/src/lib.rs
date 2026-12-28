// types: `u8::try_from(c)` of a `char` fails with `TryFromCharError` (from regex-syntax).
pub fn f(c: char, n: u32) -> bool {
    let a = u8::try_from(c);
//      ^ type: Result<u8, TryFromCharError>
    let b = u8::try_from(n);
//      ^ type: Result<u8, TryFromIntError>
    let d = char::try_from(n);
//      ^ type: Result<char, CharTryFromError>
    a.is_ok() && b.is_ok() && d.is_ok()
}
