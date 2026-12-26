// items/associated-items: associated types with bounds, equality constraints and projections.
pub trait Container {
    type Item: Clone;
    fn get(&self) -> Option<&Self::Item>;
    fn first(&self) -> Option<Self::Item> {
        self.get().cloned()
    }
}
pub struct Names(pub Vec<String>);
impl Container for Names {
    type Item = String;
    fn get(&self) -> Option<&String> {
        self.0.first()
    }
}
pub fn use_it<C: Container<Item = String>>(c: &C) -> usize {
    let f = c.first();
//      ^ type: Option<String>
    f.map_or(0, |s| s.len())
}
pub fn go(n: Names) -> usize {
    let g = n.get();
//      ^ type: Option<&String>
    use_it(&n)
}
