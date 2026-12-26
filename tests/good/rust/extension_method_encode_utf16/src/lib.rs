pub trait Folder<I>: Sized {
    fn consume_iter<T: IntoIterator<Item = I>>(self, it: T) -> Self;
}
pub fn f<F: Folder<u16>>(s: &str, folder: F) -> F { folder.consume_iter(s.encode_utf16()) }
