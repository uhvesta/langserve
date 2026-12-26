// expressions/await: await outside async, and on a value that is not a future.
pub async fn one() -> u8 {
    1
}
pub fn a() {
    one().await; // ERROR await is only allowed inside async
}
pub async fn b() {
    5u8.await; // ERROR u8 is not a future
}
