// Type arguments may stand after the variant: `Option::None::<u8>`.
pub enum Tagged<T> {
    Unit,
    New(T),
    Pair(T, T),
}
pub fn go() {
    let a = Tagged::Unit::<u8>;
//      ^ type: Tagged<u8>
    let b = Tagged::New::<u8>(1);
//      ^ type: Tagged<u8>
    let c = Tagged::Pair::<i64>(1, 2);
//      ^ type: Tagged<i64>
    let d = Option::None::<char>;
//      ^ type: Option<char>
    let e = Tagged::<u16>::New(1);
//      ^ type: Tagged<u16>
    let _ = (a, b, c, d, e);
}
