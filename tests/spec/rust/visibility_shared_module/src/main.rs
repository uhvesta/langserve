mod util;
use visibility_shared_module::both;
fn main() {
    both!();
    let _ = util::both();
    let _ = util::deep::P::new().0;
    visibility_shared_module::hidden(); // ERROR private function
    visibility_shared_module::inner::f(); // ERROR private module
    let _ = visibility_shared_module::util::deep::go(&visibility_shared_module::util::deep::P::new());
}
