// expressions/closure: async closures are called and then awaited.
pub async fn go() -> usize {
    let s = String::from("ab");
    let f = async |x: usize| s.len() + x;
    let a = f(1).await;
//      ^ type: usize
    let b = f(2).await;
    a + b
}
