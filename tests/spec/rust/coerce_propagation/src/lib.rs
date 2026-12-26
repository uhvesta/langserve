// type-coercions: expected types reach into arrays, tuples, blocks and branches.
pub fn go(flag: bool, a: &String, b: &Box<String>) {
    let arr: [&str; 2] = [a, b];
    let tup: (&str, &str) = (a, { b });
    let pick: &str = if flag { a } else { b };
    let m: &str = match flag {
        true => a,
        false => (b),
    };
    let rep: [&[u8]; 3] = [&[1, 2]; 3];
//      ^ type: [&[u8]; 3]
}
pub fn bad(a: &String) {
    let v: Vec<&str> = vec![a];
    let o: Option<&str> = Some(a);
    let w: Option<&str> = Option::map(Some(a), |x| x); // ERROR mismatched types
}
