// An arm ends after a block without a comma, also after one with a label or a keyword before it.
pub enum K {
    A(u8),
    B(u8),
    C { x: u8 },
    D(u8),
    E(u8),
}
pub fn arms(k: K, n: u8) -> u8 {
    match k {
        K::A(a) => 'out: {
            if a > n {
                break 'out 1;
            }
            2
        }
        K::B(b) => unsafe { std::ptr::read(&b) }
        K::C { x } => if x > 1 {
            x
        } else if x > 0 {
            n
        } else {
            1
        }
        K::D(d) => match d {
            0 => 1,
            _ => d,
        }
        K::E(e) => {
            let f = e;
            //  ^ type: u8
            f
        }
    }
}
#[rustfmt::skip]
pub fn one_line(k: K) -> u8 {
    match k { K::A(a) => { a } K::B(b) => unsafe { std::ptr::read(&b) } K::C { x } => { x }.max(1), K::D(d) => { d } K::E(e) => e }
}
