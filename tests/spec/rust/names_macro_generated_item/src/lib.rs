// names: recursive macro-generated top-level functions resolve and type at call sites (from axum).
pub struct Router(pub u8);
pub mod routing {
    use super::Router;
    macro_rules! top_level {
        ($name:ident, GET) => {
            top_level!(
                /// Doc for GET handler.
                $name, GET
            );
        };
        ($(#[$m:meta])* $name:ident, $val:ident) => {
            $(#[$m])*
            pub fn $name(x: u8) -> Router {
                Router(x + 1)
            }
        };
    }
    top_level!(get, GET);
}
pub fn go() -> Router {
    let r = routing::get(2);
//      ^ type: Router
    r
}
