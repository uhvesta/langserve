// macros-by-example: an expr fragment keeps its grouping inside the expansion.
macro_rules! twice {
    ($e:expr) => {
        $e * 2
    };
}
macro_rules! tts {
    ($($t:tt)*) => {
        $($t)* * 2
    };
}
pub fn go() {
    const A: [(); 6] = [(); twice!(1 + 2)];
    const B: [(); 5] = [(); tts!(1 + 2)];
    const C: [(); 6] = [(); tts!(1 + 2)]; // ERROR mismatched types
}
