// Constant declarations: a new expression list replaces both the list and the type.
package p

type A int

const (
	a A = iota
	b
	c = iota
	d
	e float32 = iota
	f
)

func use() {
	v := b
	_ = v
	//  ^ type: A
	w := d
	_ = w
	//  ^ type: int
	x := f
	//   ^ def: 12
	_ = x
	//  ^ type: float32
}

const (
	g int = 1
	h
	i, j = 2, 3
	k // ERROR missing expression
)
