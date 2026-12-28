pub fn zeros(n: usize) -> String {
    let s = "0.".to_string() + &"0".repeat(n) + "1";
    s
}
pub fn both(x: String, y: String) -> String {
    let s = x + &y;
    s
}
