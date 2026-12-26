// Type inference: a type parameter not in the parameters cannot be inferred; prefixes may be explicit.
package p

func Zero[T any]() T { var z T; return z }
func Conv[To, From ~int](f From) To { return To(f) }
func Back[From, To ~int](f From) To { return To(f) }

type N int

func use(n N) {
	var a int = Zero() // ERROR cannot infer T
	b := Zero[N]()
	_ = b
	//  ^ type: N
	c := Conv[int](n)
	_ = c
	//  ^ type: int
	_ = Back[N](n) // ERROR cannot infer To
	_ = Back[N, int](n)
	_ = Zero // ERROR generic function without instantiation
	_ = Zero[int, int] // ERROR too many type arguments
	_ = Conv(n) // ERROR cannot infer To
	_ = a
}
