struct S { n: i32 }
impl S { fn get(&self) -> i32 { self.n } }
trait T { fn put(&self); }
impl T for S {} // ERROR missing item
fn two(a: i32) -> i32 { a }
fn f(s: S) -> String {
    let a: i32 = "x"; // ERROR wrong type
    two("x"); // ERROR wrong argument
    two(1, 2); // ERROR too many
    s.nope(); // ERROR no such method
    s.zip; // ERROR no such field
    let t = s; s.get(); // ERROR moved
    let v: Vec<i32> = Vec::new(); v.nope(); // ERROR no such std method
    5 // ERROR wrong return
}
