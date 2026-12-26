// Comparison operators: the result is untyped and takes a named boolean type.
package p

type B bool

type R struct{ ok B }

func is(B) {}

func use(a, b int, m map[B]B) B {
	is(a == b)
	m[a < b] = a > b
	var r = R{ok: a != b}
	var x = a == b
	_ = x
	//  ^ type: bool
	is(x) // ERROR bool is not B
	is(!(a == b) && r.ok)
	ch := make(chan B)
	ch <- a == b
	return a >= b
}
