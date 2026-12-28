pub trait Loader {
    type RowIter<'a>: Iterator<Item = Result<i32, ()>> where Self: 'a;
    fn load(&mut self) -> Result<Self::RowIter<'_>, ()>;
}

pub struct MyLoader;
impl Loader for MyLoader {
    type RowIter<'a> = std::vec::IntoIter<Result<i32, ()>> where Self: 'a;
    fn load(&mut self) -> Result<Self::RowIter<'_>, ()> {
        Ok(vec![Ok(1)].into_iter())
    }
}

pub fn run<L: Loader>(l: &mut L) -> Result<(), ()> {
    let it = l.load()?;
//      ^ type: <L as Loader>::RowIter
    let _ = it;
    let mut m = MyLoader;
    let first = m.load()?.next().unwrap()?;
//      ^ type: i32
    let _ = first;
    Ok(())
}
