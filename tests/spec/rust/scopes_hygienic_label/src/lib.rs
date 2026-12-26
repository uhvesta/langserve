// names/scopes, macros hygiene: a label written by a caller is not the label inside the macro.
macro_rules! looped {
    ($e:expr) => {
        'l: loop {
            $e;
            break 'l;
        }
    };
}
pub fn go() {
    looped!({
        break 'l; // ERROR use of undeclared label
    });
}
