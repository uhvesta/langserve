pub struct Latch;
impl Latch {
    pub const fn new() -> Self { Latch }
    pub fn wait(&self) -> i32 { 1 }
}

pub fn run() -> i32 {
    thread_local!(static L: Latch = const { Latch::new() });
    L.with(|l| {
//          ^ type: &Latch
        let v = l.wait();
//          ^ type: i32
        v
    })
}
