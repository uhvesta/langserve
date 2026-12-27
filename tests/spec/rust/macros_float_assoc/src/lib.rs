// names: associated math functions on f32 and f64 (f64::sqrt, f64::cos, f32::sin).
pub fn calc(x: f64, y: f32) -> (f64, f64, f32) {
    let a = f64::sqrt(x);
    //  ^ type: f64
    let b = f64::cos(x);
    //  ^ type: f64
    let c = f32::sin(y);
    //  ^ type: f32
    (a, b, c)
}
