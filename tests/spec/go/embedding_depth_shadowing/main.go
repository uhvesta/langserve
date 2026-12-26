// Selectors: the shallowest depth wins, and ambiguity is an error only when the name is used.
package p

type A struct{ ID int }
type B struct{ ID string }
type Deep struct{ A }

type Amb struct {
	A
	B
}

type Win struct {
	Deep
	B
}

type Own struct {
	A
	B
	ID bool
}

func use(a Amb, w Win, o Own) {
	_ = a.ID // ERROR ambiguous selector
	_ = a.A.ID
	x := w.ID
	//     ^ def: 5
	_ = x
	//  ^ type: string
	y := o.ID
	//     ^ def: 21
	_ = y
	//  ^ type: bool
	var z = w.Deep.ID
	//  ^ type: int
	_ = z
}
