// types: trait object `dyn Frag<DB>` omits defaulted trait type parameter `SP = Def` (from diesel).
pub struct Def;
pub trait Frag<DB, SP = Def> { fn run(&self, db: &DB); }
pub fn hold<DB>(f: Box<dyn Frag<DB>>) {
    let g = f;
//      ^ type: Box<dyn Frag<DB>>
    let _ = g;
}
