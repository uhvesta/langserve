pub trait Sup {
    fn sup(&self) -> u8 {
        1
    }
}
pub trait RequestId: Sup {
    fn request_id(&self) -> Option<&'static str>;
}
pub struct Inner;
impl Sup for Inner {}
impl RequestId for Inner {
    fn request_id(&self) -> Option<&'static str> {
        Some("ok")
    }
}
