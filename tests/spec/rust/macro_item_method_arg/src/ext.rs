pub trait Tail {
    fn write_tail(&mut self) -> usize;
}

impl Tail for super::Mock {
    fn write_tail(&mut self) -> usize {
        0
    }
}
