// types: `IntoIterator` blanket projection on `R_PROJ` (`xs.into_iter()`) and `R_OPAQUE` (`impl Iterator`).
pub fn for_impl_into_iter(xs: impl IntoIterator<Item = i32>) {
    for x in xs.into_iter() {
//      ^ type: i32
        let y = x;
//          ^ type: i32
        let _ = y;
    }
}

pub fn for_generic_into_iter<I: IntoIterator<Item = u64>>(xs: I) {
    for x in xs.into_iter() {
//      ^ type: u64
        let y = x;
//          ^ type: u64
        let _ = y;
    }
}

pub fn make_iter() -> impl Iterator<Item = bool> {
    [true, false].into_iter()
}

pub fn for_opaque_iter() {
    for x in make_iter().into_iter() {
//      ^ type: bool
        let y = x;
//          ^ type: bool
        let _ = y;
    }
}
