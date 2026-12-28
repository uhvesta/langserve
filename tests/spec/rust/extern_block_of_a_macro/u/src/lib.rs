// accepted: a macro says what the functions of its `extern` block are; they need not be unsafe, nor
// take what is written.
#[m::declare]
extern "SQL" {
    fn database(x: Text) -> VarChar;
}

pub fn call() -> i32 {
    let a: i32 = database(1, "x");
    a + database::<i32, u8>(2, 3)
}
