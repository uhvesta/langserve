// Assignability: nil and literals to type parameters depend on every type in the set.
package p

type Ptr[E any] interface{ *E }
type Nillable interface{ ~*int | ~[]int }

func A[P Ptr[int]]() P          { return nil }
func B[P Nillable]() P          { return nil }
func C[P ~int | ~*int]() P      { return nil } // ERROR nil not assignable to int
func D[P any]() P               { return nil } // ERROR any
func E[P ~int | ~float64]() P   { return 1 }
func F[P ~int | ~string]() P    { return 1 } // ERROR 1 is not a string
func G[P ~int | ~int8]() P      { return 200 } // ERROR overflows int8
func H[P ~[]int]() P            { return []int{} }
func I[P ~[]int]() P            { return P{1, 2} }
func J[P ~struct{ a int }]() int {
	v := P{a: 1}
	return v.a // ERROR no field access on a type parameter
}
