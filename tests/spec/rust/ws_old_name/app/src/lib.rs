// preludes: the package name is not in scope once the dependency is renamed.
pub fn a() -> other::G {
    other::G
}
pub fn b() {
    let _ = geo::G; // ERROR unresolved crate
}
