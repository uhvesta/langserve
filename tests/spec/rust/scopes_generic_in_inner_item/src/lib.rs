// names/scopes: an inner item cannot use the outer generic parameter but may redeclare its name.
pub fn outer<T: Copy, const N: usize>(t: T) -> (T, usize) {
    fn shadow<T: Default>() -> T {
        T::default()
    }
    fn konst<const N: u8>() -> u8 {
        N
    }
    let a: u8 = shadow();
    let _b = a + konst::<2>();
    fn bad(x: T) {} // ERROR generic parameter from outer item
    (t, N)
}
