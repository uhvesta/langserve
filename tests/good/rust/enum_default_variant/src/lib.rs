#[derive(Debug, Clone, Default)]
pub enum Small<T> {
    #[default]
    Zero,
    One(T),
}
impl<T> Small<T> {
    pub fn next(&mut self) -> Option<T> {
        match std::mem::take(self) {
            Self::Zero => None,
            Self::One(v) => Some(v),
        }
    }
}
