// keywords, 2021: gen and union are ordinary names here.
pub fn a() -> u8 {
    let gen = 1u8;
    let union = 2u8;
    let r#type = gen + union;
    let t = r#type;
//      ^ type: u8
    t
}
