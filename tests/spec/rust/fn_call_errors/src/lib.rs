// expressions/call: argument count and types, and calling what is not a function.
pub fn f(a: u8, b: &str) {}
pub fn go() {
    f(1); // ERROR takes 2 arguments but 1 was supplied
    f(1, "a", 3); // ERROR takes 2 arguments but 3 were supplied
    f("a", 1); // ERROR arguments are swapped
    let n = 5u8;
    n(); // ERROR expected function
}
