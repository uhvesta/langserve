// `vec![a as _, b as _]`: what both are to be is said by who takes them.
pub trait ToSql {}
impl ToSql for String {}
impl ToSql for Option<u8> {}
pub fn execute(params: &[&dyn ToSql]) -> usize {
    params.len()
}
pub fn go(rows: Vec<(String, Option<u8>)>) -> usize {
    let params = rows
        .iter()
        .flat_map(|(a, b)| vec![a as _, b as _])
        .collect::<Vec<_>>();
    execute(&params)
}
pub fn bad() -> usize {
    "a" as usize // ERROR no such cast
}
