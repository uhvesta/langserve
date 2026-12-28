// inference: what a call's result goes to says nothing of an argument that no value could have then.
pub struct Rng;
impl Rng {
    pub fn pick<'a, T>(&mut self, options: &'a [T]) -> &'a T {
        &options[0]
    }
}
pub const A: &str = "a";
pub struct Session {
    pub least: &'static str,
    pub local: Option<&'static str>,
    pub rate: f64,
}
pub fn go(rng: &mut Rng) -> Session {
    Session {
        least: rng.pick(&[A, A, "99.0.0"]),
        local: *rng.pick(&[None, Some(A), Some("b")]),
        rate: *rng.pick(&[1.0, 0.5]),
    }
}
pub fn bad(rng: &mut Rng) -> Session {
    Session {
        least: rng.pick(&[1u8]), // ERROR mismatched types
        local: None,
        rate: 0.0,
    }
}
