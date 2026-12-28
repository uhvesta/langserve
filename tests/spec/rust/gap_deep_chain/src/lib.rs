// types: an adapter around adapters around adapters is followed to its end, also with open numbers.
pub trait Par: Sized {
    type Item;
    fn chain<C: IntoPar<Item = Self::Item>>(self, c: C) -> Chain<Self, C::Iter> {
        Chain(self, c.into_par())
    }
    fn map<F, R>(self, f: F) -> Map<Self, F>
    where
        F: Fn(Self::Item) -> R,
    {
        Map(self, f)
    }
}
pub trait IntoPar {
    type Iter: Par<Item = Self::Item>;
    type Item;
    fn into_par(self) -> Self::Iter;
}
impl<T: Par> IntoPar for T {
    type Iter = T;
    type Item = T::Item;
    fn into_par(self) -> T {
        self
    }
}
pub struct Items<T>(Vec<T>);
impl<T> Par for Items<T> {
    type Item = T;
}
impl<T> IntoPar for Vec<T> {
    type Iter = Items<T>;
    type Item = T;
    fn into_par(self) -> Items<T> {
        Items(self)
    }
}
pub struct Chain<A, B>(A, B);
impl<A, B> Par for Chain<A, B>
where
    A: Par,
    B: Par<Item = A::Item>,
{
    type Item = A::Item;
}
pub struct Map<I, F>(I, F);
impl<I, F, R> Par for Map<I, F>
where
    I: Par,
    F: Fn(I::Item) -> R,
{
    type Item = R;
}

pub fn deep() {
    let a = vec![1, 2].into_par().chain(vec![3]).chain(vec![4]).chain(vec![5]).chain(vec![6]);
    let b = a.chain(vec![7]).chain(vec![8]).map(|x| x as u8 as char);
//                                               ^ type: i32
    let _ = b;
    let a = vec![1].into_par().chain(vec![3]).map(|x| x as u8 as char);
    let c = a.chain(vec!['a']).chain(vec!['b']).map(|c| (c, 1u8)).map(|d| Some(d));
//                                                                     ^ type: (char, u8)
    let _ = c;
}
