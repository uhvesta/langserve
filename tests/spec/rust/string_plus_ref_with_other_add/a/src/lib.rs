// accepted: crate `b` does not see this impl, so `String + &String` still takes a `&str` there.
pub struct Own;
impl std::ops::Add<Own> for String {
    type Output = String;
    fn add(self, _: Own) -> String {
        self
    }
}
