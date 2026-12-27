// names: primitive types inside FnOnce slice arguments are not shadowed as locals (from rayon).
pub fn timed<F: FnOnce(&[f32], &[f32], &mut [f32])>(f: F) {
//                               ^ type: f32
    let mut a = [0.0f32; 1];
    let b = [1.0f32; 1];
    f(&b, &b, &mut a);
}
