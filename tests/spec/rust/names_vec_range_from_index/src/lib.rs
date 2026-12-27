// types: indexing `&Vec<i32>` with `start..` infers `start: usize` through `R_ADT` `Vec`.
pub fn slice_from(xs: &Vec<i32>) -> &[i32] {
    let start = match xs.first() {
//      ^ type: usize
        Some(_) => 1,
        None => 0,
    };
    &xs[start..]
}
