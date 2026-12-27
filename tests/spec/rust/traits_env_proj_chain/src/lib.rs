// types: chained concrete impl associated type resolves via supertrait HOW_ENV fallback.
pub trait ParIter: Sized {
    type Item;
}
pub trait IndexedParIter: ParIter {
    fn drive<C: Consumer<Self::Item>>(self, c: C) -> C::Result;
}
pub trait Consumer<T> {
    type Folder: Folder<T, Result = Self::Result>;
    type Result;
    fn into_folder(self) -> Self::Folder;
}
pub trait Folder<T> {
    type Result;
    fn consume(self, item: T) -> Self;
    fn complete(self) -> Self::Result;
}

pub struct Chain<A, B>(A, B);

impl<A: ParIter, B: ParIter<Item = A::Item>> ParIter for Chain<A, B> {
    type Item = A::Item;
}

impl<A: IndexedParIter, B: IndexedParIter<Item = A::Item>> IndexedParIter for Chain<A, B> {
    fn drive<C: Consumer<Self::Item>>(self, c: C) -> C::Result {
        let mut folder = c.into_folder();
//              ^ type: <C as Consumer<<A as ParIter>::Item>>::Folder
        let _ = &mut folder;
        let res = folder.complete();
//          ^ type: <C as Consumer<<A as ParIter>::Item>>::Result
        res
    }
}
