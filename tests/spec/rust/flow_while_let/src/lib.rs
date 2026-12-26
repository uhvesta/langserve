// expressions/loop, while let: the binding lives only in the body.
pub fn go(mut v: Vec<(u8, u8)>) -> u8 {
    let mut sum = 0;
    while let Some((a, b)) = v.pop() {
        sum += a * b;
    }
    let n = sum;
//      ^ type: u8
    n
}
