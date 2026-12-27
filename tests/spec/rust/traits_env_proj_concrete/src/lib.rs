// types: concrete impl associated type resolves despite supertrait HOW_ENV bound without binding.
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

pub struct IntoIter<T>(Option<T>);

impl<T: Send> ParIter for IntoIter<T> {
    type Item = T;
}

impl<T: Send> IndexedParIter for IntoIter<T> {
    fn drive<C: Consumer<Self::Item>>(self, c: C) -> C::Result {
        let mut folder = c.into_folder();
//              ^ type: <C as Consumer<T>>::Folder
        if let Some(item) = self.0 {
            folder = folder.consume(item);
        }
        let res = folder.complete();
//          ^ type: <C as Consumer<T>>::Result
        res
    }
}
