mod common;
use common::shared;
#[test]
fn t() {
    assert_eq!(shared(), 1);
}
#[test]
fn bad() {
    let _ = common::kept(); // ERROR private function
}
