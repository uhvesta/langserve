// items/implementations: inherent methods of one name on disjoint instantiations are fine.
pub struct W<T>(pub T);
impl W<u8> {
    pub fn get(&self) -> u8 {
        self.0
    }
}
impl W<String> {
    pub fn get(&self) -> &str {
        &self.0
    }
}
pub fn go(a: W<u8>, b: W<String>) {
    let x = a.get();
//      ^ type: u8
    let y = b.get();
//      ^ type: &str
}
pub fn bad(c: W<char>) {
    c.get(); // ERROR no method found
}
