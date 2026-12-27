pub trait Array { type Item; }
impl<T, const N: usize> Array for [T; N] { type Item = T; }
pub struct SmallVec<A: Array> { v: Vec<A::Item> }
pub struct IntoIter<A: Array> { data: SmallVec<A>, at: usize }
impl<A: Array> std::ops::Deref for SmallVec<A> { type Target = [A::Item]; fn deref(&self) -> &[A::Item] { &self.v } }
impl<'a, A: Array> From<&'a [A::Item]> for SmallVec<A> where A::Item: Clone {
    fn from(s: &'a [A::Item]) -> Self { SmallVec { v: s.to_vec() } }
}
impl<A: Array> IntoIter<A> { pub fn as_slice(&self) -> &[A::Item] { &self.data.v[self.at..] } }
impl<A: Array> Iterator for IntoIter<A> where A::Item: Clone { type Item = A::Item; fn next(&mut self) -> Option<A::Item> { self.at += 1; self.data.v.get(self.at - 1).cloned() } }
impl<A: Array> IntoIterator for SmallVec<A> where A::Item: Clone {
    type IntoIter = IntoIter<A>;
    type Item = A::Item;
    fn into_iter(self) -> IntoIter<A> { IntoIter { data: self, at: 0 } }
}
impl<'a, A: Array> IntoIterator for &'a SmallVec<A> {
    type Item = &'a A::Item;
    type IntoIter = std::slice::Iter<'a, A::Item>;
    fn into_iter(self) -> Self::IntoIter { self.iter() }
}
impl<A: Array + Clone> Clone for IntoIter<A> where A::Item: Clone {
    fn clone(&self) -> IntoIter<A> { SmallVec::from(self.as_slice()).into_iter() }
}
