// Satisfying a type constraint: comparable types satisfy comparable without implementing it strictly.
package p

type I interface{ M() }
type S struct{ f any }
type U struct{ f []int }

func C[T comparable]()                         {}
func CM[T interface{ comparable; M() }]()      {}
func CI[T interface{ comparable; int }]()      {}

func use() {
	C[int]()
	C[any]()
	C[I]()
	C[S]()
	C[[2]any]()
	C[U]() // ERROR not comparable
	C[[]int]() // ERROR not comparable
	C[func()]() // ERROR not comparable
	CM[I]()
	CM[any]() // ERROR any lacks M
	CI[int]()
	CI[any]() // ERROR any does not implement int
}

func Outer[P comparable, Q any]() {
	C[P]()
	C[[1]P]()
	C[Q]() // ERROR Q is not comparable
}

var v comparable // ERROR comparable used as type
