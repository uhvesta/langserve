use std::env;
pub fn f() { env::set_var("A", "1"); env::remove_var("A"); std::env::set_var("B", "1"); }
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn t() { env::set_var("A", "1"); f(); }
}
