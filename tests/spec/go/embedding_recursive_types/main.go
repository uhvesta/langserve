// Struct types: a type may contain itself only through a pointer, slice, map, channel or function.
package p

type List struct {
	next *List
	kids []List
	m    map[string]List
	f    func(List) List
	c    chan List
}

type Bad struct { // ERROR invalid recursive type
	v [2]Bad
}

type X struct { // ERROR invalid recursive type
	y Y
}

type Y struct {
	x [1]X
}

type Self struct {
	*Self
}

type A [len(B{})]int
type B [2]int

type C [len(D{})]int // ERROR invalid cycle
type D C

func use(s Self) {
	t := s.Self.Self
	_ = t
	//  ^ type: *Self
}
