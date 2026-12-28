// What a condition binds, when braces of patterns, blocks and closures are in it.
pub enum E {
    A { x: u8, y: u8 },
    B { x: u8 },
    C,
}
pub fn or_pattern(e: E, o: Option<char>) -> u8 {
    if let E::A { x, .. }
    | E::B { x, .. } =
        &e
        && let Some(c) = o
    {
        let c2 = c;
        //  ^ type: char
        let x2 = x;
        //  ^ type: &u8
        return *x2 + c2 as u8;
    }
    0
}
pub fn on_later_lines(e: E, o: Option<char>) -> u8 {
    if true
        && let E::A { x, .. }
        | E::B { x, .. } = e
        && let Some(c) = o
    {
        return x + c as u8;
    }
    match e2() {
        E::A { x, .. }
        | E::B { x } => x,
        E::C => 0,
    }
}
fn e2() -> E {
    E::A { x: 1, y: 2 }
}
pub fn block_after_and(n: u8, o: Option<char>) -> char {
    if n > 2
        && {
            let m = n + 1;
            m > 5
        }
        && let Some(c) = o
    {
        let d = c;
        //  ^ type: char
        return d;
    }
    if !{ n > 2 } || { n < 9 } {
        let k = 'x';
        return k;
    }
    'a'
}
pub fn closure_with_let(v: Vec<u8>) -> u8 {
    if v.iter().all(|item| {
        let one = item;
        //  ^ type: &u8
        (*item > 1) || *one > 3
    }) {
        return 1;
    }
    while v.iter().any(|item| {
        let two = item;
        *two > 3 && *item > 4
    }) {
        return 2;
    }
    0
}
pub fn turbofish(v: Vec<u8>, o: Option<u8>) -> usize {
    let a = v.iter().map(|b| Ok::<_, String>(*b)).count();
    let c = match o {
        Some(d) => Ok::<_, String>(d),
        None => Err::<u8, String>(String::new()),
    };
    a + c.map_or(0, |e| Some::<(u8, u8)>((e, e)).map_or(0, |f| f.0 as usize))
}
