// types: an async function that a runtime's `main` runs to its end gives its result, not a future (from tokio's macros_main).
async fn half() -> usize {
    21
}

#[rt::main]
pub async fn spawning() -> usize {
    half().await + half().await
}

pub fn f() -> usize {
    let n = spawning();
//      ^ type: usize
    let g = half;
//      ^ type: fn() -> impl Future<Output = usize> {half}
    let _ = g;
    n + 1
}
