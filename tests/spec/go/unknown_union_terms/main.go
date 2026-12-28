// Two types that are not known are not the same type.
package p

type A = Gone // ERROR undefined: Gone
type B = Lost // ERROR undefined: Lost

func pointers[K *A | *B](k K) {}

type Box[T any] struct{ v T }

func boxes[K Box[A] | Box[B]](k K) {}

func same[K *int | *int](k K)     {} // ERROR overlapping terms
func tilde[K ~[]int | []int](k K) {} // ERROR overlapping terms
