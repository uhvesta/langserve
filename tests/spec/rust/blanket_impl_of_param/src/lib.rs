// types: in `impl<T: Par> IntoPar for T` the `Item` of `T` is that of `Par`, and what is known to be
// `Par` has the impl, also `I::Iter`.
pub trait Par: Sized {
    type Item;

    fn go(self) -> Vec<Self::Item> {
        let v = fast(self);
//          ^ type: Vec<<Self as Par>::Item>
        v
    }
}
pub trait IntoPar {
    type Item;
    type Iter: Par<Item = Self::Item>;
    fn into_par(self) -> Self::Iter;
}
impl<T: Par> IntoPar for T {
    type Item = T::Item;
    type Iter = T;
    fn into_par(self) -> T {
        self
    }
}
pub fn fast<I: IntoPar<Item = T>, T>(i: I) -> Vec<T> {
    let _ = i;
    Vec::new()
}

pub fn of_param<P: Par>(p: P) {
    let a = fast(p);
//      ^ type: Vec<<P as Par>::Item>
    let _ = a;
}
pub fn of_known<P: Par<Item = u8>>(p: P) {
    let a = fast(p);
//      ^ type: Vec<u8>
    let _ = a;
}
pub fn of_projection<P: IntoPar>(p: P) {
    let a = p.into_par().into_par();
//      ^ type: <P as IntoPar>::Iter
    let b = fast(a);
//      ^ type: Vec<<P as IntoPar>::Item>
    let _ = b;
}
