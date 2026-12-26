// items/generics: const parameters, inferred from arguments and written with blocks.
pub struct Buf<T, const N: usize = 4>(pub [T; N]);
impl<T: Copy + Default, const N: usize> Buf<T, N> {
    pub fn zero() -> Self {
        Buf([T::default(); N])
    }
    pub fn double(&self) -> [u8; N] {
        [0; N]
    }
}
pub fn go() {
    let a: Buf<u8> = Buf::zero();
//      ^ type: Buf<u8>
    let d = a.double();
//      ^ type: [u8; 4]
    let b = Buf([1i16, 2]);
//      ^ type: Buf<i16, 2>
    let c = Buf::<u8, { 1 + 2 }>::zero();
//      ^ type: Buf<u8, 3>
}
pub fn bad() -> Buf<u8> {
    Buf([1, 2]) // ERROR mismatched types
}
