pub mod tokio {
    #[macro_export]
    macro_rules! select {
        (@go) => { unreachable!() };
        (@go $p:pat = $f:expr, if $c:expr => $b:block $($r:tt)*) => { if $c { let $p = $f.await; $b } else { $crate::select!(@go $($r)*) } };
        (@go $p:pat = $f:expr => $b:block $($r:tt)*) => { if true { let $p = $f.await; $b } else { $crate::select!(@go $($r)*) } };
        (@go $p:pat = $f:expr => $b:expr, $($r:tt)*) => { if true { let $p = $f.await; $b } else { $crate::select!(@go $($r)*) } };
        ($($t:tt)*) => { $crate::select!(@go $($t)*) };
    }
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
    let val: u32 = tokio::select! {
        _ = accept() => 1,
        _ = shutdown() => 2,
    };
    let _ = val;
}
