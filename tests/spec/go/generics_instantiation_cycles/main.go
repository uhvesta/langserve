// A generic function that calls itself with ever larger types would need endlessly many instances.
package p

type Box[A any] struct{ v A }

func nest[A any](b Box[A], n int) any { // ERROR instantiation cycle
	if n == 0 {
		return b
	}
	return nest(Box[Box[A]]{b}, n-1)
}
