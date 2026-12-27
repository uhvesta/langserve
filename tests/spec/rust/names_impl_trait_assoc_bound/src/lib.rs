// types: associated type bound `impl IntoIterator<Item: Borrow<i32>>` compiles and resolves `x.borrow()`.
use std::borrow::Borrow;

pub fn sum_all(xs: impl IntoIterator<Item: Borrow<i32>>) -> i32 {
//             ^ type: impl IntoIterator<Item : Borrow<i32>>
    let mut total = 0;
    for x in xs {
        total += *x.borrow();
    }
    total
}
