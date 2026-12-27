// Top-level generic type parameters must not leak past their type declaration.
package p

type Box[S ~[]E, E any] struct {
	cmp func(E) int
}

func Make[S ~[]E, E any](cmp func(E) int) Box[S, E] {
	//            ^ def: 8
	//            ^ type: E
	return Box[S, E]{cmp: cmp}
}
