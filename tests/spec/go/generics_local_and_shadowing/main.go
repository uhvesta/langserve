// Type parameter declarations: scope, shadowing of package names and predeclared identifiers.
package p

type T struct{ a int }

func A[T any](v T) T {
	_ = v.a // ERROR type parameter T hides the struct
	return v
}

func B[int any](v int) int {
	var x int = v
	return x + 1 // ERROR int is a type parameter here
}

func C[x any](x int) {} // ERROR x redeclared

func D[P any, Q []P](q Q) P { return q[0] }

func E[P any](p P) {
	var q P = p
	{
		type P int
		var r P = 1
		q = r // ERROR local P is not the type parameter
	}
	_ = q
}

func use(t T) {
	_ = A(t).a
	w := D([]int{})
	_ = w
	//  ^ type: int
}
