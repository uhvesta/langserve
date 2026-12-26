// Calls among generic functions that come back to the same types need no new instances.
package p

type List[P any] struct{ next *List[P] }

func (l List[Q]) all() []List[Q] { return []List[Q]{l} }

func even[A, B any](a A, b B, n int) bool { return n == 0 || odd(b, a, n-1) }

func odd[A, B any](a A, b B, n int) bool { return n != 0 && even[B, A](b, a, n-1) }

func outer[A any](a A) {
	inner(&a)
	inner([]A{a})
}

func inner[B any](b B) {
	if false {
		inner(b)
	}
}
