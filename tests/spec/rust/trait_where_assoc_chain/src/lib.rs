// trait-bounds: projections through several bounds resolve step by step.
pub trait Graph {
    type Node: Label;
    fn root(&self) -> Self::Node;
}
pub trait Label {
    type Text: AsRef<str>;
    fn label(&self) -> Self::Text;
}
pub struct N;
impl Label for N {
    type Text = &'static str;
    fn label(&self) -> &'static str {
        "n"
    }
}
pub struct G;
impl Graph for G {
    type Node = N;
    fn root(&self) -> N {
        N
    }
}
pub fn name<X: Graph>(g: &X) -> usize {
    g.root().label().as_ref().len()
}
pub fn go() {
    let t = G.root().label();
//      ^ type: &str
    let n = name(&G);
//      ^ type: usize
}
pub fn bad() -> usize {
    name(&N) // ERROR N is not a Graph
}
