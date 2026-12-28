pub struct Line;
pub struct Text(pub &'static str);
pub trait Format {}
impl Format for Line {}
impl Format for Text {}
pub struct Out;
#[macro_use]
mod macros;
pub fn format(_: u8, _: &[&dyn Format]) -> Result<Out, ()> {
    Ok(Out)
}
