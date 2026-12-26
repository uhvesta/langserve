// items/generics, items/structs: every type and lifetime parameter must be used.
use std::marker::PhantomData;
pub struct Ok1<T>(PhantomData<T>);
pub struct Ok2<'a, T: 'a>(&'a [T]);
pub struct Bad<T>; // ERROR type parameter is never used
pub struct Bad2<'a>(u8); // ERROR lifetime parameter is never used
