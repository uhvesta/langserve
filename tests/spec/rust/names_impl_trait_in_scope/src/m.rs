pub trait RequestId {
    fn request_id(&self) -> Option<&str>;
}
pub struct Inner;
impl RequestId for Inner {
    fn request_id(&self) -> Option<&str> {
        None
    }
}
