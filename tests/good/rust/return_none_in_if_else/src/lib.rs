pub struct S { bw: f64, bdp: u32, n: u32 }
impl S {
    pub fn calculate(&mut self, bytes: usize, bw: f64) -> Option<u32> {
        if bw < self.bw {
            self.stabilize();
            return None;
        } else {
            self.bw = bw;
        }
        if bytes >= self.bdp as usize * 2 / 3 {
            self.bdp = (bytes * 2).min(100) as u32;
            self.n /= 2;
            Some(self.bdp)
        } else {
            self.stabilize();
            None
        }
    }
    fn stabilize(&mut self) { if self.n < 10 { self.n += 1; } }
}
