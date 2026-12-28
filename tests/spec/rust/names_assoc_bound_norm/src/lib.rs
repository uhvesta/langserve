// Mirrors rayon/tests/producer_split_at.rs:43:
// `IntoPar::Iter` has associated-type bound `ParIter<Item = Self::Item>`.
// `<<I as IntoPar>::Iter as ParIter>::Item` must normalize to `<I as IntoPar>::Item`.

pub trait ParIter {
    type Item;
    fn collect_vec(self) -> Vec<Self::Item>;
}

pub trait IndexedParIter: ParIter {
    fn with_prod(self) -> Vec<Self::Item>;
}

pub trait IntoPar {
    type Iter: ParIter<Item = Self::Item>;
    type Item;
    fn into_par(self) -> Self::Iter;
}

pub fn forward<I>(iter: I)
where
    I: IntoPar<Iter: IndexedParIter>,
{
    let result = iter.into_par().with_prod();
//      ^ type: Vec<<I as IntoPar>::Item>
    let _ = result;
}
