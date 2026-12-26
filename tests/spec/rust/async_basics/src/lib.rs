// expressions/await, await: an async fn returns a future; .await is only valid in async context.
pub async fn one() -> u8 {
    1
}
pub async fn go() -> u16 {
    let fut = one();
    let a = fut.await;
//      ^ type: u8
    let b = async { a + 1 }.await;
//      ^ type: u8
    let c = async move { u16::from(b) };
    c.await
}
pub fn bad() -> u8 {
    one() // ERROR mismatched types
}
