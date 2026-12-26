// A type argument that is stored by value makes a type part of itself.
package p

type box[P any] struct{ v P }
type ref[P any] struct{ v *P }
type many[P any] []P
type wrap[P any] box[P]

type A struct { // ERROR invalid recursive type
	b box[A]
}

type B [2]wrap[B] // ERROR invalid recursive type

type C struct{ b box[many[C]] }

type D struct{ r ref[D] }

type E struct{ b box[func(E) E] }

type self[P any] struct {
	next self[*P] // ERROR invalid recursive type
}

func _() {
	type F struct { // ERROR invalid recursive type
		b box[box[F]]
	}
	type G struct{ m map[string]box[G] }
	type I interface{ I } // ERROR invalid recursive type
	var g G
	_ = g.m["a"].v.m
}

var _ box[box[int]]
