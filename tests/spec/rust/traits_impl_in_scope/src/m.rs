pub trait RequestId {
    fn request_id(&self) -> Option<&'static str>;
    fn other(&self) -> bool {
        true
    }
}
pub struct Inner;
impl RequestId for Inner {
    fn request_id(&self) -> Option<&'static str> {
        Some("ok")
    }
}
