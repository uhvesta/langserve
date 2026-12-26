// expressions/method-call: a method on an unsuffixed literal needs its type to be known.
pub fn ok() {
    let a: u32 = 2;
    let b = a.pow(3);
//      ^ type: u32
    let c = 2u64.checked_add(1);
//      ^ type: Option<u64>
}
pub fn bad() {
    let x = 2;
    x.pow(3); // ERROR ambiguous numeric type
}
