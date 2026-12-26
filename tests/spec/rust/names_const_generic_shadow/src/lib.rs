// names/scopes, namespaces: a type wins over a const parameter where the argument is a bare name.
pub struct A<const N: usize>;
#[allow(non_camel_case_types)]
pub struct N;
pub struct B<T>(pub T);
pub fn bad<const N: usize>(a: A<N>) {} // ERROR type provided when a constant was expected
pub fn ok<const N: usize>(a: A<{ N }>) -> A<{ N }> {
    let n = N;
//      ^ type: usize
    a
}
