// types: a closure or `async` block that never ends gives `!`, unless something else is asked of it.
use std::future::Future;

pub fn run<F: Future>(f: F) -> Option<F::Output> {
    let _ = f;
    None
}
pub fn catch<T>(f: impl FnOnce() -> T) -> Result<T, u8> {
    Ok(f())
}

pub fn never() {
    let a = std::thread::spawn(|| panic!());
//      ^ type: JoinHandle<!>
    let b = run(async { loop {} });
//      ^ type: Option<!>
    let c = catch(|| std::process::exit(1));
//      ^ type: Result<!, u8>
    let _ = (a, b, c);
}

pub fn asked() -> Result<i32, u8> {
    let a = catch(|| panic!());
//      ^ type: Result<i32, u8>
    let b: Option<String> = run(async { panic!() });
    let c = catch(|| if b.is_some() { return 1u16 } else { panic!() });
//      ^ type: Result<u16, u8>
    let _ = c;
    a
}
