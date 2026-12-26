// items/generics: a const parameter has an integral, bool or char type and no operations in braces.
pub struct A<const N: usize>;
pub struct B<const S: &'static str>; // ERROR forbidden const parameter type
pub fn f<const N: usize>() -> A<{ N + 1 }> { // ERROR generic parameters may not be used in const operations
    loop {}
}
