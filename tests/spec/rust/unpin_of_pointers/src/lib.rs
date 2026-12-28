// types: a reference, a `Box` and a `Pin` of those are `Unpin` whatever they point to, so a method of
// a trait that `Pin<P>` has for `P: Unpin` is taken of the pin, not of what it points to.
use std::ops::DerefMut;
use std::pin::Pin;

pub trait Stream {
    type Item;
}
impl<P> Stream for Pin<P>
where
    P: DerefMut + Unpin,
    P::Target: Stream,
{
    type Item = <P::Target as Stream>::Item;
}
pub struct Next<'a, S: ?Sized>(&'a mut S);
pub trait StreamExt: Stream {
    fn next(&mut self) -> Next<'_, Self>
    where
        Self: Unpin,
    {
        Next(self)
    }
}
impl<T: ?Sized + Stream> StreamExt for T {}

pub struct Counter(std::marker::PhantomPinned);
impl Stream for Counter {
    type Item = i32;
}

pub fn uses(mut a: Pin<&mut Counter>, mut b: Pin<Box<Counter>>, mut c: Pin<Box<dyn Stream<Item = u8>>>) {
    let x = a.next();
//      ^ type: Next<Pin<&mut Counter>>
    let y = b.next();
//      ^ type: Next<Pin<Box<Counter>>>
    let mut p = Pin::new(&mut b);
    let z = p.next();
//      ^ type: Next<Pin<&mut Pin<Box<Counter>>>>
    let _ = (x.0, z.0);
    let _ = c.next();
}
