use crate::__composite as composite;
use crate::__define as define;

define! {
    #[body = "missing"]
    /// Says that it is missing.
    pub struct Missing;
}
define! {
    #[body = "bad"]
    pub struct Data(Error);
}
composite! {
    /// Either.
    pub enum Rejection {
        Data,
        Missing,
    }
}
