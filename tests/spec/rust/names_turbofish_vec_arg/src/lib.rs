// types: `collect::<Vec<_>>()` infers element type `&str` rather than bare `Vec`.
pub fn collect_strs() -> Vec<&'static str> {
    let ws = ["a", "b"].into_iter().collect::<Vec<_>>();
//                                            ^ type: Vec<&str>
    ws
}
