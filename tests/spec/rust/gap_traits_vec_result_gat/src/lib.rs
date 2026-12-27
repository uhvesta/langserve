// types: Vec<Result<U, Err>> inferred from GAT RowIter<'conn> push in diesel insert_with_default_for_sqlite pattern.
pub struct Err;

pub trait Load<U> {
    type RowIter<'a>: Iterator<Item = Result<U, Err>>
    where
        Self: 'a;
    fn load<'a>(&'a self) -> Result<Self::RowIter<'a>, Err>;
}

pub fn collect_rows<U, L: Load<U>>(loaders: Vec<L>) -> Result<std::vec::IntoIter<Result<U, Err>>, Err> {
    let mut results = Vec::with_capacity(loaders.len());
//          ^ type: Vec<Result<U, Err>>
    for l in loaders {
        if let Some(r) = l.load()?.next() {
            results.push(r);
        }
    }
    Ok(results.into_iter())
}
