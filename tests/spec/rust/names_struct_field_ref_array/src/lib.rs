// types: struct field types preserve `Option<&[u8]>`, `[u8; 8]`, and `&str`.
pub struct Entry<'a> {
    pub magic: Option<&'static [u8]>,
//      ^ type: Option<&[u8]>
    pub header: [u8; 8],
//      ^ type: [u8; 8]
    pub glob: &'a str,
//      ^ type: &str
}
