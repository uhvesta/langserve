// Selectors: a field and a method at the same depth are ambiguous; a shallower one hides.
package p

type F struct{ Run int }
type M struct{}

func (M) Run() {}

type Both struct {
	F
	M
}

type Inner struct{ M }

type Hide struct {
	F
	Inner
}

type Runner interface{ Run() }

func use(b Both, h Hide) {
	b.Run() // ERROR ambiguous
	_ = b.F.Run
	var r Runner = b // ERROR ambiguous method is not in the method set
	n := h.Run
	_ = n
	//  ^ type: int
	var s Runner = h // ERROR Run is a field
	h.Inner.Run()
	_, _ = r, s
}
