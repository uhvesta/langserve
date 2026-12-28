mod tokio {
    #[macro_export]
    macro_rules! join { ($($e:expr),+) => { ($($e.await,)+) } }
    #[macro_export]
    macro_rules! try_join { ($($e:expr),+) => { async { Ok::<_, &'static str>(($($e.await?,)+)) }.await } }
    pub use crate::{join, try_join};
}

async fn a() -> i32 { 1 }
async fn b() -> &'static str { "hi" }
async fn r1() -> Result<i32, &'static str> { Ok(1) }
async fn r2() -> Result<bool, &'static str> { Ok(true) }

pub async fn check_join() {
    let one = tokio::join!(a());
//      ^ type: (i32,)
    let pair = tokio::join!(a(), b());
//      ^ type: (i32, &str)
    let _ = (one, pair);
}

pub async fn check_try_join() -> Result<(), &'static str> {
    let (x, y) = tokio::try_join!(r1(), r2())?;
//       ^ type: i32
//          ^ type: bool
    let _ = (x, y);
    Ok(())
}
