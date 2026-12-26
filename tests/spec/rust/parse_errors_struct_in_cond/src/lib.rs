// expressions/if: a struct literal is not allowed bare in an if condition.
pub struct S {
    pub a: bool,
}
pub fn f() {
    if S { a: true }.a {} // ERROR struct literals are not allowed here
}
