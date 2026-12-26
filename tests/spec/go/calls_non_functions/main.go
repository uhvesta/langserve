// Calls: only values of function type, possibly through a type parameter, can be called.
package p

type F func() int

func g[T ~func() string](f T) string { return f() }

func use(f F, p *F, x int) {
	v := f()
	_ = v
	//  ^ type: int
	_ = (*p)()
	_ = p() // ERROR cannot call pointer to function
	_ = x() // ERROR cannot call int
	var w = g(func() string { return "" })
	_ = w
	//  ^ type: string
}
