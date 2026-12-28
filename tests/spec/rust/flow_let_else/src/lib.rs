// statements, let else: bindings last after the statement and the else block must diverge.
pub fn ok(o: Option<u8>) -> u8 {
    let o = {
//      ^ type: u8
        let Some(o) = o else {
            let fallback = o;
            return 0;
        };
        o
    };
    o
}
pub fn bad(o: Option<u8>) {
    let Some(x) = o else { // ERROR else block does not diverge
        0;
    };
}
fn stop() -> ! {
    std::process::exit(1)
}
macro_rules! leave {
    () => {
        return
    };
}
pub fn ways(o: Option<u8>, b: bool) {
    let Some(_) = o else {
        if b {
            return;
        } else {
            panic!("no")
        }
    };
    let Some(_) = o else { stop() };
    let Some(_) = o else {
        stop();
    };
    let Some(_) = o else {
        leave!();
    };
    let Some(_) = o else {
        match b {
            true => return,
            false => std::process::abort(),
        }
    };
    loop {
        let Some(_) = o else {
            let _ = b;
            break;
        };
        let Some(_) = o else { loop {} };
    }
}
pub fn half(o: Option<u8>, b: bool) {
    let Some(_) = o else { // ERROR else block does not diverge
        if b {
            return;
        }
    };
}
