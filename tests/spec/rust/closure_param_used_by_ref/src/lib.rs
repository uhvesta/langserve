// closures: `&mut |key, ..|` for a `&mut dyn FnMut(String, ..)` takes its parameters from there, whatever `&key` is used for first.
pub trait De {
    fn read_map(&mut self, consumer: &mut dyn FnMut(String, &mut dyn De) -> Result<(), u8>) -> Result<(), u8>;
}
pub fn entry(key: &str) -> usize {
    key.len()
}
pub fn go(de: &mut dyn De, consumer: &mut dyn FnMut(String, &mut dyn De) -> Result<(), u8>) -> Result<(), u8> {
    de.read_map(&mut |key, inner| {
        let n = entry(&key);
        let _ = n;
        consumer(key, inner)
    })
}
pub fn bad(de: &mut dyn De, take: fn(u8)) -> Result<(), u8> {
    de.read_map(&mut |key, _| {
        let _ = entry(&key);
        take(key); // ERROR mismatched types
        Ok(())
    })
}
