pub mod tokio {
    #[macro_export]
    macro_rules! select { ($($t:tt)*) => {}; }
    pub use select;
}

pub struct Stream;
pub async fn accept() -> Result<(Stream, u16), ()> { Ok((Stream, 0)) }
pub async fn shutdown() -> bool { true }

pub async fn serve() {
    tokio::select! {
        res = accept() => {
            let (s, port) = res.unwrap();
//               ^ type: Stream
            let _ = port;
        }
        flag = shutdown(), if true => {
            let ok = flag;
//              ^ type: bool
            let _ = ok;
        }
    }
}
